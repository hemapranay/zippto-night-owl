-- Costs come from cost_sheet.json
CREATE OR REPLACE TABLE store_cost AS
WITH nights AS (
  SELECT unnest(generate_series(DATE '2026-09-28',
    (SELECT CAST(MAX(created_ist) AS DATE) FROM orders_clean), INTERVAL 1 DAY)) AS night
)
SELECT s.city, COUNT(*) AS store_nights, COUNT(*) * 2300.0 AS store_cost
FROM raw_stores s CROSS JOIN nights
WHERE lower(s.night_enabled) = 'true'
GROUP BY s.city;

CREATE OR REPLACE TABLE store_cost_by_week AS
WITH nights AS (
  SELECT unnest(generate_series(DATE '2026-09-28',
    (SELECT CAST(MAX(created_ist) AS DATE) FROM orders_clean), INTERVAL 1 DAY)) AS night
)
SELECT s.city, CAST(date_trunc('week', nights.night) AS DATE) AS week_start,
       COUNT(*) * 2300.0 AS store_cost
FROM raw_stores s CROSS JOIN nights
WHERE lower(s.night_enabled) = 'true'
GROUP BY 1,2;

CREATE OR REPLACE TABLE order_margin AS
SELECT *, net_revenue - rider_cost - packaging_cost - night_store_cost AS margin
FROM (
  SELECT o.*,
    0.22 * (o.gmv - o.discount) + o.delivery_fee AS net_revenue,
    CAST(r.rider_cost_per_order AS DOUBLE) AS rider_cost,
    7.0 AS packaging_cost,
    CASE WHEN o.is_night
         THEN c.store_cost / COUNT(*) OVER (PARTITION BY o.city, o.week_start, o.is_night)
         ELSE 0 END AS night_store_cost
  FROM orders_clean o
  JOIN raw_cost_rider_by_hour r ON o.order_hour = CAST(r.hour AS INTEGER)
  LEFT JOIN store_cost_by_week c ON o.city = c.city AND o.week_start = c.week_start
  WHERE o.since_launch
) t;
