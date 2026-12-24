from pathlib import Path
import duckdb

con = duckdb.connect("data/clean/zippto.duckdb")
con.execute(Path("sql/margin.sql").read_text(encoding="utf-8-sig"))

def show(sql):
    print(con.execute(sql).df().to_string(index=False), "\n")

show("SELECT * FROM store_cost ORDER BY city")
for group in ["is_night", "city, is_night",
              "city, CASE WHEN order_hour<4 THEN '00-04' WHEN order_hour<6 THEN '04-06' WHEN order_hour<22 THEN '06-22' ELSE '22-24' END"]:
    show(f"""SELECT {group}, COUNT(*) AS orders,
             ROUND(AVG(net_revenue),2) AS net_rev, ROUND(AVG(rider_cost),2) AS rider,
             ROUND(AVG(night_store_cost),2) AS store, ROUND(AVG(margin),2) AS margin,
             ROUND(AVG(margin - 0.22*refund_amount),2) AS margin_if_refunds_deducted
             FROM order_margin GROUP BY ALL ORDER BY ALL""")

# Stable report artifact: city x requested hour bands, including city night cost.
unit = con.execute("""
SELECT city,
  CASE WHEN order_hour < 4 THEN '00-04' WHEN order_hour < 6 THEN '04-06'
       WHEN order_hour < 22 THEN '06-22' ELSE '22-24' END AS hour_band,
  COUNT(*) AS orders, ROUND(AVG(net_revenue),2) AS net_revenue_per_order,
  ROUND(AVG(rider_cost),2) AS rider_cost_per_order,
  ROUND(AVG(packaging_cost),2) AS packaging_cost_per_order,
  ROUND(AVG(night_store_cost),2) AS store_cost_per_order,
  ROUND(AVG(margin),2) AS contribution_margin_per_order
FROM order_margin GROUP BY 1,2 ORDER BY 1,2
""").df()
unit.to_csv("report/unit_economics.csv", index=False)
con.close()
