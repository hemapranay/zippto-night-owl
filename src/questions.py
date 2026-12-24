from pathlib import Path
import duckdb

con = duckdb.connect("data/clean/zippto.duckdb", read_only=True)
S = "FROM orders_clean WHERE since_launch"
M = "FROM order_margin"

Q = {
 "Q1 Clean delivered orders": "SELECT COUNT(*) AS orders FROM orders_clean",
 "Q2 Net GMV by city": f"SELECT city, ROUND(SUM(gmv-refund_amount),2) AS net_gmv {S} GROUP BY city ORDER BY net_gmv DESC",
 "Q3 Night order share %": f"SELECT ROUND(100*AVG(is_night::INT),2) AS pct {S}",
 "Q4 AOV": f"SELECT is_night, ROUND(AVG(gmv),2) AS aov {S} GROUP BY is_night",
 "Q5 On-time %": f"SELECT is_night, ROUND(100*AVG((delivered_minutes<=promised_minutes)::INT),2) AS on_time, COUNT(*)-COUNT(delivered_minutes) AS missing {S} GROUP BY is_night",
 "Q6 Margin per order": f"SELECT is_night, ROUND(AVG(margin),2) AS margin {M} GROUP BY is_night",
 "Q7 Worst night city": f"SELECT city, ROUND(AVG(margin),2) AS margin {M} WHERE is_night GROUP BY city ORDER BY margin LIMIT 1",
 "Q8 Night repeat rate %": f"SELECT ROUND(100*AVG((n>=2)::INT),2) AS pct, COUNT(*) AS customers FROM (SELECT customer_id, COUNT(*) AS n {S} AND is_night GROUP BY customer_id)",
 "Q9 Refund rate %": f"SELECT is_night, ROUND(100*SUM(refund_amount)/SUM(gmv),2) AS pct {S} GROUP BY is_night",
 "Q10 Duplicates removed": "SELECT (SELECT COUNT(*) FROM raw_orders)-(SELECT COUNT(*) FROM dedup_orders) AS removed",
 "Q11 Raw UTC rows": "SELECT COUNT(*) AS utc_rows FROM raw_orders WHERE created_at LIKE '%Z'",
 "Q12 Experiment": f"""
WITH n AS (SELECT customer_id, COUNT(*) AS k {S} AND is_night GROUP BY customer_id),
g AS (SELECT experiment_group, COUNT(*) AS users, SUM(COALESCE(k,0)) AS night_orders,
      AVG(COALESCE(k,0)) AS per_user
      FROM raw_experiment_assignment LEFT JOIN n USING (customer_id) GROUP BY experiment_group)
SELECT *, ROUND(100*(per_user / MAX(per_user) FILTER (WHERE experiment_group='control') OVER () - 1),2) AS lift_pct FROM g""",
}

out = ["# Answer table"]
for name, sql in Q.items():
    res = con.execute(sql).df().to_string(index=False)
    print(f"\n{name}\n{res}")
    out.append(f"\n## {name}\n\n```\n{res}\n```\n\n```sql\n{sql.strip()}\n```")

Path("report/answer_table.md").write_text("\n".join(out), encoding="utf-8")
con.close()
