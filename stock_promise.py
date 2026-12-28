"""Shared stock for many sales channels: never oversell, pick earliest expiry first, safe to retry."""
import threading
from datetime import date

class Stock:
    def __init__(self):
        self.lots, self.orders, self._lock = [], {}, threading.Lock()

    def receive(self, sku, qty, warehouse, expiry=date.max):
        with self._lock:
            self.lots.append({"sku": sku, "qty": qty, "wh": warehouse, "expiry": expiry})

    def available(self, sku, today):
        return sum(l["qty"] for l in self.lots if l["sku"] == sku and l["expiry"] > today)

    def reserve(self, order_id, lines, today):
        """lines: {sku: qty}. All or nothing. The same order_id again returns the first answer."""
        with self._lock:
            if order_id in self.orders:
                return self.orders[order_id]
            short = {s: q - self.available(s, today) for s, q in lines.items() if q > self.available(s, today)}
            if short:
                return {"ok": False, "short": short}      # not remembered: it may succeed after restock
            picks = []
            for sku, need in lines.items():
                usable = [l for l in self.lots if l["sku"] == sku and l["expiry"] > today and l["qty"]]
                for lot in sorted(usable, key=lambda l: l["expiry"]):
                    take = min(need, lot["qty"])
                    if take:
                        lot["qty"] -= take
                        need -= take
                        picks.append((lot, take))
            self.orders[order_id] = {"ok": True, "picks": picks}
            return self.orders[order_id]

    def cancel(self, order_id):
        """Puts stock back once; cancelling twice does nothing."""
        with self._lock:
            order = self.orders.get(order_id)
            if not order or not order["ok"]:
                return False
            for lot, qty in order["picks"]:
                lot["qty"] += qty
            self.orders[order_id] = {"ok": False, "cancelled": True}
            return True

if __name__ == "__main__":
    s, today = Stock(), date(2026, 1, 1)
    s.receive("DATES-1KG", 5, "Dubai", date(2026, 6, 1))
    s.receive("DATES-1KG", 3, "Kuwait", date(2026, 3, 1))
    r = s.reserve("shopify-1001", {"DATES-1KG": 4}, today)
    print([(lot["wh"], q) for lot, q in r["picks"]])
    print(s.reserve("amazon-77", {"DATES-1KG": 6}, today))
