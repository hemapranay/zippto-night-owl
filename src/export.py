import duckdb
con = duckdb.connect("data/clean/zippto.duckdb", read_only=True)
con.execute("""
COPY (
 WITH base AS (
  SELECT o.order_id, o.customer_id, o.city, o.store_id, o.week_start, o.created_ist,
    o.order_hour, o.is_night, o.since_launch, o.gmv, o.refund_amount,
    CASE WHEN o.order_hour<4 THEN '00-04' WHEN o.order_hour<6 THEN '04-06'
         WHEN o.order_hour<22 THEN '06-22' ELSE '22-24' END AS hour_band,
    a.experiment_group,
    (o.delivered_minutes<=o.promised_minutes)::INT AS on_time,
    0.22*(o.gmv-o.discount)+o.delivery_fee-CAST(r.rider_cost_per_order AS DOUBLE)-7 AS pre_store
  FROM orders_clean o
  JOIN raw_cost_rider_by_hour r ON o.order_hour=CAST(r.hour AS INT)
  LEFT JOIN raw_experiment_assignment a USING (customer_id)),
 stores AS (SELECT city, COUNT(*) AS n FROM raw_stores
            WHERE lower(night_enabled)='true' GROUP BY city)
 SELECT base.*, pre_store - CASE WHEN is_night AND since_launch
     THEN n*7*2300.0/COUNT(*) OVER (PARTITION BY city, week_start, is_night)
     ELSE 0 END AS margin
 FROM base LEFT JOIN stores USING (city)
) TO 'dashboard/orders.parquet' (FORMAT parquet)""")
print("Exported")
