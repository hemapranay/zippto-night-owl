import duckdb

con = duckdb.connect("data/clean/zippto.duckdb", read_only=True)
con.execute("""
COPY (
  SELECT o.order_id, o.customer_id, o.city, o.store_id, o.week_start,
    o.created_ist, o.order_hour, o.is_night, o.since_launch, o.gmv,
    o.refund_amount,
    CASE WHEN o.order_hour < 4 THEN '00-04'
         WHEN o.order_hour < 6 THEN '04-06'
         WHEN o.order_hour < 22 THEN '06-22' ELSE '22-24' END AS hour_band,
    a.experiment_group,
    (o.delivered_minutes <= o.promised_minutes)::INT AS on_time,
    o.net_revenue, o.rider_cost, o.packaging_cost, o.night_store_cost, o.margin
  FROM order_margin o
  LEFT JOIN raw_experiment_assignment a USING (customer_id)
) TO 'dashboard/orders.parquet' (FORMAT parquet)
""")
print("Exported")
con.close()
