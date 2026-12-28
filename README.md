# stock-promise
Shared stock for several sales channels and warehouses:
- never oversells (all or nothing, safe with threads)
- picks the earliest expiry first and skips expired lots
- a repeated order id takes stock once; cancel returns it once

Run: `python stock_promise.py` · Test: `python -m unittest`

Python standard library only. In memory and single process; in production the same rules belong in a database transaction.
