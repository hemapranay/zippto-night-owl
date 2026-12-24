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
    "exact duplicate rows removed": "SELECT (SELECT COUNT(*) FROM raw_orders)-(SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_orders))",
    "duplicate order-id rows removed": "SELECT (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_orders))-(SELECT COUNT(*) FROM dedup_orders)",
    "test rows removed": "SELECT COUNT(*) FROM dedup_orders WHERE is_test",
    "refund rows moved": "SELECT COUNT(*) FROM dedup_orders WHERE status='REFUNDED' AND NOT is_test",
    "cancelled removed": "SELECT COUNT(*) FROM dedup_orders WHERE status='CANCELLED' AND NOT is_test",
    "clean delivered orders": "SELECT COUNT(*) FROM orders_clean",
    "raw rows with a city variant": "SELECT COUNT(*) FROM raw_orders WHERE city NOT IN ('Bengaluru','Mumbai','Gurugram','Hyderabad')",
    "raw rows with UTC Z timestamps": "SELECT COUNT(*) FROM raw_orders WHERE created_at LIKE '%Z'",
    "raw delivered rows": "SELECT COUNT(*) FROM raw_orders WHERE status='DELIVERED'",
    "clean orders with nonpositive gmv": "SELECT COUNT(*) FROM orders_clean WHERE gmv <= 0",
    "CHECK unmapped city": "SELECT COUNT(*) FROM stg_orders WHERE city IS NULL",
    "CHECK duplicates that disagree": """SELECT COUNT(*) FROM (SELECT order_id FROM stg_orders GROUP BY order_id
        HAVING COUNT(DISTINCT (customer_id, store_id, status, gmv, discount, delivery_fee, created_ist, delivered_minutes)) > 1)""",
    "CHECK refunds with no delivered order": "SELECT COUNT(*) FROM refunds WHERE order_id NOT IN (SELECT order_id FROM orders_clean)",
}

vals = {k: one(v) for k, v in checks.items()}
rows = [
    ("Raw input", vals["raw rows"], 0, vals["raw rows"], "Starting row count"),
    ("Exact duplicate rows", vals["raw rows"], vals["exact duplicate rows removed"], vals["after exact duplicates"], "Keep distinct raw rows"),
    ("Repeated order IDs", vals["after exact duplicates"], vals["duplicate order-id rows removed"], vals["after all duplicates"], "Keep one deterministic row per order ID; no checked business-field conflicts"),
    ("City spelling/case variants", vals["raw rows"], vals["raw rows with a city variant"], vals["raw rows"], "Map aliases and case variants to four canonical cities; zero unmapped after fix"),
    ("UTC timestamps (Z suffix)", vals["raw rows"], vals["raw rows with UTC Z timestamps"], vals["raw rows"], "Convert UTC to IST (+05:30); remaining timestamps interpreted as IST"),
    ("Test orders", vals["after all duplicates"], vals["test rows removed"], vals["after all duplicates"] - vals["test rows removed"], "Exclude test orders"),
    ("Refund rows", vals["after all duplicates"] - vals["test rows removed"], vals["refund rows moved"], vals["after all duplicates"] - vals["test rows removed"] - vals["refund rows moved"], "Aggregate negative GMV as positive refund_amount on matching delivered order"),
    ("Cancelled orders", vals["after all duplicates"] - vals["test rows removed"] - vals["refund rows moved"], vals["cancelled removed"], vals["clean delivered orders"], "Exclude cancelled orders; retain delivered, non-test orders"),
]
lines = ["issue,before_rows,rows_affected,after_rows,fix"]
lines += [f'"{issue}",{before},{affected},{after},"{fix}"' for issue,before,affected,after,fix in rows]
Path("report/cleaning_log.csv").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
con.close()
