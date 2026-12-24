import duckdb
con = duckdb.connect("data/clean/zippto.duckdb", read_only=True)

def show(title, sql):
    print(f"\n--- {title} ---")
    print(con.execute(sql).df().to_string(index=False))

show("timestamp formats", """
    SELECT source_system,
           regexp_replace(created_at, '[0-9]', '9', 'g') AS format,
           COUNT(*) AS n
    FROM raw_orders GROUP BY ALL ORDER BY ALL""")

for col in ["status", "is_test", "city"]:
    show(col, f"""
        SELECT '[' || {col} || ']' AS value, COUNT(*) AS n,
               MIN(TRY_CAST(gmv AS DOUBLE)) AS min_gmv,
               MAX(TRY_CAST(gmv AS DOUBLE)) AS max_gmv
        FROM raw_orders GROUP BY ALL ORDER BY ALL""")

show("duplicates", """
    SELECT COUNT(*) AS all_rows,
           (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_orders)) AS distinct_rows,
           COUNT(DISTINCT order_id) AS distinct_ids,
           COUNT(DISTINCT order_id || '|' || status) AS distinct_id_status
    FROM raw_orders""")

show("sample refunds", """
    SELECT * FROM raw_orders WHERE order_id IN
      (SELECT order_id FROM raw_orders WHERE status = 'REFUNDED' ORDER BY order_id LIMIT 2)
    ORDER BY order_id""")

show("same id and status, more than one version", """
    SELECT * FROM raw_orders WHERE order_id IN
      (SELECT order_id FROM (SELECT DISTINCT * FROM raw_orders)
       GROUP BY order_id, status HAVING COUNT(*) > 1 ORDER BY order_id LIMIT 3)
    ORDER BY order_id, status""")
