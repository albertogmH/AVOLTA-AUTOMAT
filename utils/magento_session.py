"""Automatic Magento Admin session shared by the topsort-magento scripts.

`admin_session(division)` loads the credentials from utils/config.py (.env), logs in
once with `login_magento_admin`, fixes the QA User-Agent and Referer, tracks HTTP 429
and paces Admin operations. Credentials are never printed, returned or exposed to the
caller; the browser (and with it the session) is closed when the block ends.

    with admin_session("div5") as session:
        session.pace()                      # call before every Admin operation
        session.page.goto(session.admin_url + "cms/block/")
        session.check_rate_limit()          # raises RateLimited after any 429

Parallel workers (one own login and browser window per worker, shared global pacing):

    results = run_parallel("div5", items, handler, workers=2, headless=False)
    # handler(session, item) must call session.pace() before every Admin operation

Smoke test (login only, no Admin reads): python3 utils/magento_session.py --div div5 [--headed]
Exit codes: 0 OK, 2 usage/configuration, 3 HTTP 429, 4 BLOCKED (login not confirmed).
"""

import argparse
import sys
import threading
import time
from collections import deque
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
# Server limit: 15 requests / 10 s per IP (static and media excluded); stay below it.
BUDGET_REQUESTS = 10
BUDGET_WINDOW_SECONDS = 10
MAX_WORKERS = 3
UNCOUNTED_PATHS = ("/static/", "/media/")
PENDING = "PENDING"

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
    """At least OPERATION_GAP_SECONDS between the start of consecutive Admin operations.

    Thread-safe: the start slot is reserved under a lock, so concurrent workers share one
    global cadence instead of each pacing on its own.
    """

    def __init__(self, gap=OPERATION_GAP_SECONDS, clock=time.monotonic, sleep=time.sleep):
        self.gap, self.clock, self.sleep, self.last = gap, clock, sleep, None
        self._lock = threading.Lock()

    def begin(self):
        with self._lock:
            now = self.clock()
            start = now if self.last is None else max(now, self.last + self.gap)
            self.last = start
        if start > now:
            self.sleep(start - now)


class RequestBudget:
    """Sliding window of counted (non static/media) requests shared by every worker."""

    def __init__(self, limit=BUDGET_REQUESTS, window=BUDGET_WINDOW_SECONDS,
                 clock=time.monotonic, sleep=time.sleep):
        self.limit, self.window, self.clock, self.sleep = limit, window, clock, sleep
        self._stamps, self._lock = deque(), threading.Lock()

    def _trim(self, now):
        while self._stamps and self._stamps[0] <= now - self.window:
            self._stamps.popleft()

    def record(self, url):
        if any(marker in urlsplit(url).path for marker in UNCOUNTED_PATHS):
            return
        with self._lock:
            self._stamps.append(self.clock())

    def wait_for_room(self, cost=3, reserve=False):
        """Block until `cost` more requests fit inside the window (cost: expected requests).

        reserve=True also books those requests, for callers that cannot observe real traffic
        (the host-browser bridge) and so count them up front.
        """
        while True:
            with self._lock:
                now = self.clock()
                self._trim(now)
                free = self.limit - len(self._stamps)
                wait = 0 if free >= cost or not self._stamps else self._stamps[0] + self.window - now
                if wait <= 0 and reserve:
                    self._stamps.extend([now] * cost)
            if wait <= 0:
                return
            self.sleep(wait)


class SharedState:
    """Process-wide pacing and 429 flag, shared by all sessions, workers and divisions."""

    def __init__(self):
        self.pacer, self.budget = Pacer(), RequestBudget()
        self.rate_limited = threading.Event()


SHARED = SharedState()


def suggest_workers(operation_seconds, gap=OPERATION_GAP_SECONDS):
    """Workers worth running: global starts are `gap` apart, so more only help long operations."""
    return max(1, min(MAX_WORKERS, int(operation_seconds // gap)))


class AdminSession:
    def __init__(self, page, admin_url, shared):
        self.page, self.admin_url, self._shared = page, admin_url, shared

    def pace(self, expected_requests=3):
        """Call before every Admin operation: global start gap plus request budget."""
        self.check_rate_limit()
        self._shared.pacer.begin()
        self._shared.budget.wait_for_room(expected_requests)

    def check_rate_limit(self):
        if self._shared.rate_limited.is_set():
            raise RateLimited("HTTP 429 observed in the Admin.")


@contextmanager
def admin_session(division, headless=True, shared=SHARED):
    """Yield an authenticated AdminSession for a division, or raise Blocked/RateLimited.

    headless=False opens a visible browser window the user can watch.
    """
    from playwright.sync_api import sync_playwright
    from utils.functions import login_magento_admin

    credentials = MAGENTO_CREDENTIALS[division]
    missing = [name for name, value in (
        ("MAGENTO_USERNAME", credentials["username"]),
        (f"MAGENTO_PASSWORD_{division.upper()}", credentials["password"])) if not value]
    if missing:
        raise MissingConfiguration(f"Missing configuration in .env: {', '.join(missing)}.")
    admin_url = DIVISIONS_URL[division]
    if shared.rate_limited.is_set():
        raise RateLimited("HTTP 429 already observed in this process.")
    pacer = shared.pacer

    def add_referer(route):
        route.continue_(headers={**route.request.headers, "referer": REFERER})

    def note_status(response):
        if response.status == 429:
            shared.rate_limited.set()

    def count_request(request):
        shared.budget.record(request.url)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=headless, channel="chromium" if headless else None)
        try:
            context = browser.new_context(user_agent=USER_AGENT)
            context.set_default_timeout(OPERATION_TIMEOUT_MS)
            context.route("**/*", add_referer)
            context.on("response", note_status)
            context.on("request", count_request)
            page = context.new_page()
            say(f"{division.upper()}: logging in to Magento Admin...")
            pacer.begin()
            if not login_magento_admin(page, f"{admin_url}dashboard", credentials["username"],
                                       credentials["password"], timeout=OPERATION_TIMEOUT_MS,
                                       on_failure=lambda reason: say(f"BLOCKED: {reason}")):
                if shared.rate_limited.is_set():
                    raise RateLimited("HTTP 429 during login.")
                raise Blocked("Automatic login was not confirmed (rejected credentials or MFA); "
                              "ask the user for a manual login.")
            if urlsplit(page.url).netloc != urlsplit(admin_url).netloc:
                raise Blocked("The Admin session is not on the approved origin.")
            yield AdminSession(page, admin_url, shared)
            if shared.rate_limited.is_set():
                raise RateLimited("HTTP 429 observed during the Admin session.")
        finally:
            browser.close()


def run_parallel(division, items, handler, workers=2, headless=False, shared=SHARED):
    """Run handler(session, item) over items with up to MAX_WORKERS logged-in workers.

    Each worker logs in once on its own (no session is exported or copied) and all of them
    share the global pacing/budget. A 429 or Blocked stops every worker and leaves the rest
    of the items as PENDING. Returns [(item, outcome)] in input order, where outcome is the
    handler result, the exception raised for that item, or PENDING. If no worker could log in,
    the first login error is raised.
    """
    items = list(items)
    workers = max(1, min(MAX_WORKERS, workers, len(items) or 1))
    queue, stop = deque(enumerate(items)), threading.Event()
    results, failures, lock = {}, [], threading.Lock()

    def take():
        with lock:
            return None if stop.is_set() or not queue else queue.popleft()

    def work():
        try:
            with admin_session(division, headless=headless, shared=shared) as session:
                while (job := take()) is not None:
                    index, item = job
                    try:
                        results[index] = handler(session, item)
                    except (RateLimited, Blocked) as error:
                        results[index] = error
                        stop.set()
                        return
                    except Exception as error:  # item-level failure must not hide the others
                        results[index] = error
        except (RateLimited, Blocked, MissingConfiguration) as error:
            stop.set()
            failures.append(error)

    threads = [threading.Thread(target=work) for _ in range(workers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    if failures and not results:
        raise failures[0]
    return [(item, results.get(index, PENDING)) for index, item in enumerate(items)]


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
    parser.add_argument("--headed", action="store_true", help="show the browser window")
    args = parser.parse_args(argv)
    try:
        with admin_session(args.div, headless=not args.headed):
            print(f"OK {args.div}: Admin login confirmed.")
        return EXIT_OK
    except (Blocked, RateLimited, MissingConfiguration) as error:
        return exit_code_for(error)


if __name__ == "__main__":
    sys.exit(main())
