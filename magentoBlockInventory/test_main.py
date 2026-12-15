import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import main as inventory


class FakePage:
    def __init__(self, results):
        self.results, self.urls = list(results), []

    def evaluate(self, script, argument):
        self.urls.append(argument["url"])
        return self.results.pop(0)


def grid_page(count, total, start=1, prefix="banner-category-"):
    return {"status": 200, "valid": True, "total": total, "items": [
        {"block_id": str(start + n), "title": "T", "identifier": f"{prefix}{start + n}",
         "is_active": "1", "stores": "All Store Views", "update_time": "2026-01-01"}
        for n in range(count)]}


class InventoryTests(unittest.TestCase):
    def pacer(self):
        return inventory.Pacer(gap=0)

    def test_parse_stores_reads_hierarchy_and_strips_markup(self):
        stores = inventory.parse_stores("Main<br/>&nbsp;&nbsp;&nbsp;Group<br/>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>View</b>")
        self.assertEqual([(s["depth"], s["name"]) for s in stores], [(0, "Main"), (1, "Group"), (2, "View")])

    def test_menu_selection_is_exact_identifier_only(self):
        rows = [inventory.normalize_row({"block_id": n, "identifier": i, "is_active": 1})
                for n, i in enumerate(["menu_banner_12", "menu_banner_123", "menu_banner_12_old", "menu_banner_beauty"], 1)]
        kept = inventory.select_rows(rows, "menu", ["12"])
        self.assertEqual([row["identifier"] for row in kept], ["menu_banner_12"])

    def test_reads_all_pages_until_total(self):
        page = FakePage([grid_page(200, 250), grid_page(50, 250, start=201)])
        rows, total, pages = inventory.read_query(page, self.pacer(), "https://x/admin/", "banner-category-")
        self.assertEqual((len(rows), total, pages), (250, 250, 2))
        self.assertIn("paging%5Bcurrent%5D=2", page.urls[1])

    def test_incomplete_page_is_retried_once_then_blocked(self):
        page = FakePage([grid_page(10, 250), grid_page(10, 250)])
        with self.assertRaises(inventory.Blocked):
            inventory.read_query(page, self.pacer(), "https://x/admin/", "banner-category-")
        self.assertEqual(len(page.urls), 2)

    def test_429_stops_without_retry(self):
        page = FakePage([{"status": 429, "valid": False}])
        with self.assertRaises(inventory.RateLimited):
            inventory.read_query(page, self.pacer(), "https://x/admin/", "banner-category-")
        self.assertEqual(len(page.urls), 1)

    def test_non_json_response_is_blocked(self):
        page = FakePage([{"status": 200, "valid": False}] * 2)
        with self.assertRaises(inventory.Blocked):
            inventory.read_query(page, self.pacer(), "https://x/admin/", "banner-category-")

    def test_pacer_waits_between_operation_starts(self):
        now, slept = [100.0], []
        pacer = inventory.Pacer(gap=7, clock=lambda: now[0], sleep=slept.append)
        pacer.begin()
        now[0] += 2
        pacer.begin()
        self.assertEqual(slept, [5.0])


if __name__ == "__main__":
    unittest.main()
