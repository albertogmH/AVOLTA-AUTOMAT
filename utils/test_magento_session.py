import sys
import threading
import unittest
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from utils import magento_session as ms


class RequestBudgetTests(unittest.TestCase):
    def test_static_and_media_are_not_counted_and_window_blocks(self):
        now, slept = [0.0], []
        budget = ms.RequestBudget(limit=4, window=10, clock=lambda: now[0],
                                  sleep=lambda s: (slept.append(s), now.__setitem__(0, now[0] + s)))
        budget.record("https://x/static/a.js")
        budget.record("https://x/media/a.png")
        for _ in range(4):
            budget.record("https://x/adminpanel/cms/block/")
        budget.wait_for_room(cost=1)
        self.assertEqual(slept, [10.0])


class PacerTests(unittest.TestCase):
    def test_concurrent_starts_are_spaced_globally(self):
        now, slept, lock = [0.0], [], threading.Lock()

        def sleep(seconds):
            with lock:
                slept.append(seconds)

        pacer = ms.Pacer(gap=7, clock=lambda: now[0], sleep=sleep)
        threads = [threading.Thread(target=pacer.begin) for _ in range(3)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(sorted(slept), [7.0, 14.0])


class RunParallelTests(unittest.TestCase):
    def setUp(self):
        self.shared = ms.SharedState()
        self.original = ms.admin_session

        @contextmanager
        def fake_session(division, headless=True, shared=None):
            yield object()

        ms.admin_session = fake_session

    def tearDown(self):
        ms.admin_session = self.original

    def test_results_keep_input_order_and_item_errors_do_not_stop_others(self):
        def handler(session, item):
            if item == 2:
                raise ValueError("boom")
            return item * 10

        out = ms.run_parallel("div1", [1, 2, 3], handler, workers=3, shared=self.shared)
        self.assertEqual([item for item, _ in out], [1, 2, 3])
        self.assertEqual(out[0][1], 10)
        self.assertIsInstance(out[1][1], ValueError)
        self.assertEqual(out[2][1], 30)

    def test_rate_limit_stops_remaining_items(self):
        def handler(session, item):
            raise ms.RateLimited("429")

        out = ms.run_parallel("div1", [1, 2, 3, 4], handler, workers=1, shared=self.shared)
        self.assertIsInstance(out[0][1], ms.RateLimited)
        self.assertEqual([outcome for _, outcome in out[1:]], [ms.PENDING] * 3)

    def test_suggest_workers_only_scales_with_long_operations(self):
        self.assertEqual(ms.suggest_workers(5), 1)
        self.assertEqual(ms.suggest_workers(15), 2)
        self.assertEqual(ms.suggest_workers(100), ms.MAX_WORKERS)


if __name__ == "__main__":
    unittest.main()
