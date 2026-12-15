"""Read-only Magento Admin inventory of CMS block metadata (CLPBANNER / MENUBANNER mode B).

Logs in with the credentials of utils/config.py (loaded from .env, never printed or
returned), reads the Content > Blocks grid JSON from inside the logged-in page and
writes metadata only (block ID, title, identifier, status, store views, update time).
The grid `content` field is dropped inside the browser and never reaches Python.
It never opens a block, saves, creates, exports or changes grid bookmarks.

Usage:
    python3 magentoBlockInventory/main.py --div div5 --environment production \
        --mode clp --output /path/outside/repo/div5-clp-map.json
    python3 magentoBlockInventory/main.py --div div9 --environment staging \
        --mode menu --ids 12,34,56 --output /path/outside/repo/div9-menu-map.json

Exit codes: 0 OK, 2 usage/configuration, 3 HTTP 429 (stop all network, wait 330 s),
4 BLOCKED (login rejected/MFA, unexpected grid response or incomplete read).
"""

import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.config import DIVISIONS
from utils.magento_session import (EXIT_OK, OPERATION_TIMEOUT_MS, Blocked, MissingConfiguration, Pacer,
                                   RateLimited, admin_session, exit_code_for, say)

PAGE_SIZE = 200
CLP_PREFIX = "banner-category-"
MENU_PREFIX = "menu_banner_"
GRID_PATH = "mui/index/render/"


# Metadata is selected inside the page so the (possibly large) block content never leaves it.
FETCH_SCRIPT = """async ({url, timeout}) => {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeout);
    try {
        const response = await fetch(url, {
            credentials: 'same-origin',
            signal: controller.signal,
            headers: {'X-Requested-With': 'XMLHttpRequest', 'Accept': 'application/json'},
        });
        let data = null;
        try { data = JSON.parse(await response.text()); } catch (error) { data = null; }
        if (!data || !Array.isArray(data.items)) return {status: response.status, valid: false};
        return {
            status: response.status,
            valid: true,
            total: data.totalRecords,
            items: data.items.map(item => ({
                block_id: item.block_id, title: item.title, identifier: item.identifier,
                is_active: item.is_active, stores: item.store_id, update_time: item.update_time,
            })),
        };
    } catch (error) {
        return {status: 0, valid: false};
    } finally {
        clearTimeout(timer);
    }
}"""


def parse_stores(value):
    """Return [{"depth": n, "name": str}] from the grid store column (untrusted text)."""
    if isinstance(value, list):
        return [{"depth": 0, "name": clean_text(item)} for item in value]
    text = html.unescape(str(value or "").replace("&nbsp;", " "))
    stores = []
    for line in re.split(r"<br\s*/?>|\n", text):
        name = re.sub(r"<[^>]*>", "", line)
        if name.strip():
            stores.append({"depth": (len(name) - len(name.lstrip(" "))) // 3, "name": clean_text(name)})
    return stores


def clean_text(value):
    return re.sub(r"[\x00-\x1f\x7f]+", " ", html.unescape(str(value or ""))).strip()


def normalize_row(item):
    return {
        "block_id": str(item.get("block_id") or ""),
        "title": clean_text(item.get("title")),
        "identifier": clean_text(item.get("identifier")),
        "enabled": str(item.get("is_active")).strip().lower() in ("1", "true", "enabled"),
        "stores": parse_stores(item.get("stores")),
        "update_time": clean_text(item.get("update_time")),
    }


def select_rows(rows, mode, ids):
    """Keep only target blocks: exact identifier for menu, prefix for CLP."""
    if mode == "menu":
        wanted = {f"{MENU_PREFIX}{category_id}" for category_id in ids}
        return [row for row in rows if row["identifier"] in wanted]
    return [row for row in rows if row["identifier"].startswith(CLP_PREFIX)]


def category_id_of(identifier):
    match = re.fullmatch(rf"(?:{re.escape(CLP_PREFIX)}|{re.escape(MENU_PREFIX)})([0-9]+)", identifier)
    return match.group(1) if match else None


def check_page(result, page_number, rows_so_far):
    """Validate one grid page; return (total, rows) or raise RateLimited/Blocked."""
    if result.get("status") == 429:
        raise RateLimited("HTTP 429 reading the blocks grid.")
    if not result.get("valid") or result.get("status") != 200:
        raise Blocked(f"Unexpected blocks grid response (HTTP {result.get('status')}, page {page_number}).")
    total = result.get("total")
    if isinstance(total, str) and total.isdigit():
        total = int(total)
    if not isinstance(total, int) or isinstance(total, bool) or total < 0:
        raise Blocked("The blocks grid did not return a valid total.")
    rows = [normalize_row(item) for item in result["items"]]
    ids = [row["block_id"] for row in rows]
    if not all(ids) or len(set(ids)) != len(ids) or set(ids) & {row["block_id"] for row in rows_so_far}:
        raise Blocked(f"Duplicate or empty block IDs on grid page {page_number}.")
    return total, rows


def grid_url(admin_url, term, page_number):
    query = urlencode({
        "namespace": "cms_block_listing",
        "filters[placeholder]": "true",
        "filters[identifier]": term,
        "paging[pageSize]": PAGE_SIZE,
        "paging[current]": page_number,
        "sorting[field]": "block_id",
        "sorting[direction]": "asc",
        "isAjax": "true",
    })
    return f"{admin_url}{GRID_PATH}?{query}"


def read_query(page, pacer, admin_url, term):
    """Read every grid page of an identifier filter; rows read must equal the grid total."""
    rows, total, page_number = [], None, 1
    while total is None or len(rows) < total:
        for attempt in (1, 2):
            pacer.begin()
            result = page.evaluate(FETCH_SCRIPT, {
                "url": grid_url(admin_url, term, page_number), "timeout": OPERATION_TIMEOUT_MS})
            try:
                page_total, page_rows = check_page(result, page_number, rows)
                if total is not None and page_total != total:
                    raise Blocked("The grid total changed while reading.")
                if len(page_rows) != min(PAGE_SIZE, page_total - len(rows)):
                    raise Blocked(f"Incomplete grid page {page_number}.")
                break
            except Blocked:
                # One retry of the affected page; RateLimited is never retried.
                if attempt == 2:
                    raise
        total = page_total
        rows.extend(page_rows)
        page_number += 1
    return rows, total, page_number - 1


def build_inventory(args, page, admin_url, pacer):
    terms = [CLP_PREFIX] if args.mode == "clp" else [f"{MENU_PREFIX}{item}" for item in args.ids]
    queries, blocks, discarded = [], [], 0
    for term in terms:
        rows, total, pages = read_query(page, pacer, admin_url, term)
        kept = select_rows(rows, args.mode, args.ids)
        discarded += len(rows) - len(kept)
        blocks.extend(kept)
        queries.append({"filter": term, "total": total, "rows_read": len(rows), "pages": pages})
        say(f"{term}: {len(rows)}/{total} rows in {pages} page(s), {len(kept)} kept.")
    block_ids = [row["block_id"] for row in blocks]
    if len(set(block_ids)) != len(block_ids):
        raise Blocked("Duplicate block IDs across queries.")
    for row in blocks:
        row["category_id"] = category_id_of(row["identifier"])
    return {
        "division": args.div,
        "environment": args.environment,
        "mode": args.mode,
        "queries": queries,
        "discarded_rows": discarded,
        "blocks": blocks,
    }


def parse_arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--div", required=True, choices=DIVISIONS)
    parser.add_argument("--environment", required=True, choices=("production", "staging"))
    parser.add_argument("--mode", required=True, choices=("clp", "menu"))
    parser.add_argument("--ids", default="", help="menu only: comma-separated Category IDs")
    parser.add_argument("--output", required=True, help="JSON file for the metadata map")
    args = parser.parse_args(argv)
    ids = [part.strip() for part in args.ids.split(",") if part.strip()]
    if args.mode == "menu" and (not ids or not all(part.isdigit() and int(part) > 0 for part in ids)):
        parser.error("--mode menu needs --ids with positive numeric Category IDs.")
    if args.mode == "clp" and ids:
        parser.error("--ids is only valid with --mode menu.")
    args.ids = list(dict.fromkeys(str(int(part)) for part in ids))
    return args


def run(args):
    with admin_session(args.div) as session:
        inventory = build_inventory(args, session.page, session.admin_url, session.pacer)
        session.check_rate_limit()
    Path(args.output).write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK {args.div} {args.mode}: {len(inventory['blocks'])} blocks, "
          f"{inventory['discarded_rows']} discarded rows -> {args.output}")
    return EXIT_OK


def main(argv=None):
    args = parse_arguments(sys.argv[1:] if argv is None else argv)
    try:
        return run(args)
    except (Blocked, RateLimited, MissingConfiguration) as error:
        return exit_code_for(error)


if __name__ == "__main__":
    sys.exit(main())
