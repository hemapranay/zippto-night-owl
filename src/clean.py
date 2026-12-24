from pathlib import Path
import duckdb

con = duckdb.connect("data/clean/zippto.duckdb")
con.execute(Path("sql/clean.sql").read_text(encoding="utf-8-sig"))

def one(sql):
    return con.execute(sql).fetchone()[0]

checks = {
    "raw rows": "SELECT COUNT(*) FROM raw_orders",
    "after exact duplicates": "SELECT COUNT(*) FROM stg_orders",
    "after all duplicates": "SELECT COUNT(*) FROM dedup_orders",
    "test rows removed": "SELECT COUNT(*) FROM dedup_orders WHERE is_test",
    "refund rows moved": "SELECT COUNT(*) FROM dedup_orders WHERE status='REFUNDED' AND NOT is_test",
    "cancelled removed": "SELECT COUNT(*) FROM dedup_orders WHERE status='CANCELLED' AND NOT is_test",
    "clean delivered orders": "SELECT COUNT(*) FROM orders_clean",
    "raw rows with a city variant": "SELECT COUNT(*) FROM raw_orders WHERE city NOT IN ('Bengaluru','Mumbai','Gurugram','Hyderabad')",
    "CHECK unmapped city": "SELECT COUNT(*) FROM stg_orders WHERE city IS NULL",
    "CHECK duplicates that disagree": """SELECT COUNT(*) FROM (SELECT order_id FROM stg_orders GROUP BY order_id
        HAVING COUNT(DISTINCT (customer_id, store_id, status, gmv, discount, delivery_fee, created_ist, delivered_minutes)) > 1)""",
    "CHECK refunds with no delivered order": "SELECT COUNT(*) FROM refunds WHERE order_id NOT IN (SELECT order_id FROM orders_clean)",
}

lines = ["step,rows"] + [f"{k},{one(v)}" for k, v in checks.items()]
Path("report/cleaning_log.csv").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
con.close()
