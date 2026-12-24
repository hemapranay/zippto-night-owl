CREATE OR REPLACE TABLE stg_orders AS
SELECT order_id, customer_id, store_id, rider_id,
  CASE WHEN lower(trim(city)) IN ('blr','bangalore','bengaluru') THEN 'Bengaluru'
       WHEN lower(trim(city)) IN ('bombay','mumbai') THEN 'Mumbai'
       WHEN lower(trim(city)) IN ('gurgaon','gurugram') THEN 'Gurugram'
       WHEN lower(trim(city)) IN ('hyd','hyderabad') THEN 'Hyderabad' END AS city,
  CASE WHEN created_at LIKE '%Z'
       THEN CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP) + INTERVAL 330 MINUTE
       ELSE CAST(created_at AS TIMESTAMP) END AS created_ist,
  source_system, status,
  CAST(gmv AS DOUBLE) AS gmv,
  CAST(discount AS DOUBLE) AS discount,
  CAST(delivery_fee AS DOUBLE) AS delivery_fee,
  promo_code,
  CAST(promised_minutes AS DOUBLE) AS promised_minutes,
  CAST(delivered_minutes AS DOUBLE) AS delivered_minutes,
  lower(is_test) = 'true' AS is_test
FROM (SELECT DISTINCT * FROM raw_orders);

CREATE OR REPLACE TABLE dedup_orders AS
SELECT * FROM stg_orders
QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY source_system) = 1;

CREATE OR REPLACE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') AS order_id, SUM(-gmv) AS refund_amount
FROM dedup_orders WHERE status = 'REFUNDED' AND NOT is_test
GROUP BY 1;

CREATE OR REPLACE TABLE orders_clean AS
SELECT o.*, COALESCE(r.refund_amount, 0) AS refund_amount,
  hour(created_ist) AS order_hour,
  hour(created_ist) < 4 AS is_night,
  created_ist >= TIMESTAMP '2026-09-28 00:00:00' AS since_launch,
  CAST(date_trunc('week', created_ist) AS DATE) AS week_start
FROM dedup_orders o LEFT JOIN refunds r USING (order_id)
WHERE status = 'DELIVERED' AND NOT is_test;
