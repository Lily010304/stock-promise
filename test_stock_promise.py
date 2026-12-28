import threading, unittest
from datetime import date
from stock_promise import Stock
D = date(2026, 1, 1)

class Tests(unittest.TestCase):
    def setUp(self):
        self.s = Stock()
        self.s.receive("A", 5, "late", date(2026, 9, 1))
        self.s.receive("A", 3, "soon", date(2026, 2, 1))
    def test_earliest_expiry_first(self):
        picks = self.s.reserve("1", {"A": 4}, D)["picks"]
        self.assertEqual([(l["wh"], q) for l, q in picks], [("soon", 3), ("late", 1)])
    def test_retry_takes_stock_once(self):
        self.s.reserve("1", {"A": 4}, D); self.s.reserve("1", {"A": 4}, D)
        self.assertEqual(self.s.available("A", D), 4)
    def test_all_or_nothing(self):
        r = self.s.reserve("1", {"A": 1, "B": 1}, D)
        self.assertFalse(r["ok"]); self.assertEqual(self.s.available("A", D), 8)
    def test_expired_not_sold(self):
        self.assertEqual(self.s.available("A", date(2026, 3, 1)), 5)
    def test_cancel_once(self):
        self.s.reserve("1", {"A": 2}, D)
        self.assertTrue(self.s.cancel("1")); self.assertFalse(self.s.cancel("1"))
        self.assertEqual(self.s.available("A", D), 8)
    def test_no_oversell_under_threads(self):
        results = []
        ts = [threading.Thread(target=lambda i=i: results.append(self.s.reserve(str(i), {"A": 1}, D)["ok"])) for i in range(30)]
        [t.start() for t in ts]; [t.join() for t in ts]
        self.assertEqual(sum(results), 8)

if __name__ == "__main__": unittest.main()
