"""Automatic Magento Admin session shared by the topsort-magento scripts.

`admin_session(division)` loads the credentials from utils/config.py (.env), logs in
once with `login_magento_admin`, fixes the QA User-Agent and Referer, tracks HTTP 429
and paces Admin operations. Credentials are never printed, returned or exposed to the
caller; the browser (and with it the session) is closed when the block ends.

    with admin_session("div5") as session:
        session.pace()                      # call before every Admin operation
        session.page.goto(session.admin_url + "cms/block/")
        session.check_rate_limit()          # raises RateLimited after any 429

Smoke test (login only, no Admin reads): python3 utils/magento_session.py --div div5
Exit codes: 0 OK, 2 usage/configuration, 3 HTTP 429, 4 BLOCKED (login not confirmed).
"""

import argparse
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.config import DIVISIONS, DIVISIONS_URL, MAGENTO_CREDENTIALS

USER_AGENT = "Avolta_QA_Tester"
REFERER = "https://www.shopdutyfree.com/brands/avolta-qa-checker"
OPERATION_GAP_SECONDS = 7
OPERATION_TIMEOUT_MS = 35000

EXIT_OK, EXIT_USAGE, EXIT_RATE_LIMITED, EXIT_BLOCKED = 0, 2, 3, 4


class Blocked(RuntimeError):
    pass


class RateLimited(RuntimeError):
    pass


class MissingConfiguration(RuntimeError):
    pass


def say(message):
    print(message, file=sys.stderr, flush=True)


class Pacer:
    """At least OPERATION_GAP_SECONDS between the start of consecutive Admin operations."""

    def __init__(self, gap=OPERATION_GAP_SECONDS, clock=time.monotonic, sleep=time.sleep):
        self.gap, self.clock, self.sleep, self.last = gap, clock, sleep, None

    def begin(self):
        if self.last is not None:
            self.sleep(max(0, self.last + self.gap - self.clock()))
        self.last = self.clock()


class AdminSession:
    def __init__(self, page, admin_url, pacer, state):
        self.page, self.admin_url, self.pacer, self._state = page, admin_url, pacer, state

    def pace(self):
        self.pacer.begin()

    def check_rate_limit(self):
        if self._state["rate_limited"]:
            raise RateLimited("HTTP 429 observed in the Admin.")


@contextmanager
def admin_session(division, headless=True):
    """Yield an authenticated AdminSession for a division, or raise Blocked/RateLimited."""
    from playwright.sync_api import sync_playwright
    from utils.functions import login_magento_admin

    credentials = MAGENTO_CREDENTIALS[division]
    missing = [name for name, value in (
        ("MAGENTO_USERNAME", credentials["username"]),
        (f"MAGENTO_PASSWORD_{division.upper()}", credentials["password"])) if not value]
    if missing:
        raise MissingConfiguration(f"Missing configuration in .env: {', '.join(missing)}.")
    admin_url = DIVISIONS_URL[division]
    state = {"rate_limited": False}
    pacer = Pacer()

    def add_referer(route):
        route.continue_(headers={**route.request.headers, "referer": REFERER})

    def note_status(response):
        state["rate_limited"] = state["rate_limited"] or response.status == 429

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless, channel="chromium" if headless else None)
        try:
            context = browser.new_context(user_agent=USER_AGENT)
            context.set_default_timeout(OPERATION_TIMEOUT_MS)
            context.route("**/*", add_referer)
            context.on("response", note_status)
            page = context.new_page()
            say(f"{division.upper()}: logging in to Magento Admin...")
            pacer.begin()
            if not login_magento_admin(page, f"{admin_url}dashboard", credentials["username"],
                                       credentials["password"], timeout=OPERATION_TIMEOUT_MS,
                                       on_failure=lambda reason: say(f"BLOCKED: {reason}")):
                if state["rate_limited"]:
                    raise RateLimited("HTTP 429 during login.")
                raise Blocked("Automatic login was not confirmed (rejected credentials or MFA); "
                              "ask the user for a manual login.")
            if urlsplit(page.url).netloc != urlsplit(admin_url).netloc:
                raise Blocked("The Admin session is not on the approved origin.")
            yield AdminSession(page, admin_url, pacer, state)
            if state["rate_limited"]:
                raise RateLimited("HTTP 429 observed during the Admin session.")
        finally:
            browser.close()


def exit_code_for(error):
    """Map a session error to an exit code, reporting it on stderr."""
    if isinstance(error, RateLimited):
        say(f"429: {error} Stop all network and wait 330 s before any recovery check.")
        return EXIT_RATE_LIMITED
    if isinstance(error, MissingConfiguration):
        say(str(error))
        return EXIT_USAGE
    say(f"BLOCKED: {error}")
    return EXIT_BLOCKED


def main(argv=None):
    parser = argparse.ArgumentParser(description="Smoke test: automatic Magento Admin login only.")
    parser.add_argument("--div", required=True, choices=DIVISIONS)
    args = parser.parse_args(argv)
    try:
        with admin_session(args.div):
            print(f"OK {args.div}: Admin login confirmed.")
        return EXIT_OK
    except (Blocked, RateLimited, MissingConfiguration) as error:
        return exit_code_for(error)


if __name__ == "__main__":
    sys.exit(main())
