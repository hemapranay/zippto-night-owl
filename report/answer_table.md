# Answer table

## Q1 Clean delivered orders

```
 orders
 316981
```

```sql
SELECT COUNT(*) AS orders FROM orders_clean
```

## Q2 Net GMV by city

```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```

```sql
SELECT city, ROUND(SUM(gmv-refund_amount),2) AS net_gmv FROM orders_clean WHERE since_launch GROUP BY city ORDER BY net_gmv DESC
```

## Q3 Night order share %

```
  pct
16.89
```

```sql
SELECT ROUND(100*AVG(is_night::INT),2) AS pct FROM orders_clean WHERE since_launch
```

## Q4 AOV

```
 is_night    aov
     True 475.08
    False 575.30
```

```sql
SELECT is_night, ROUND(AVG(gmv),2) AS aov FROM orders_clean WHERE since_launch GROUP BY is_night
```

## Q5 On-time %

```
 is_night  on_time  missing
    False    66.58        0
     True    80.31        0
```

```sql
SELECT is_night, ROUND(100*AVG((delivered_minutes<=promised_minutes)::INT),2) AS on_time, COUNT(*)-COUNT(delivered_minutes) AS missing FROM orders_clean WHERE since_launch GROUP BY is_night
```

## Q6 Margin per order

```
 is_night  margin
     True  -21.52
    False   97.17
```

```sql
SELECT is_night, ROUND(AVG(margin),2) AS margin FROM order_margin GROUP BY is_night
```

## Q7 Worst night city

```
     city  margin
Hyderabad  -52.14
```

```sql
SELECT city, ROUND(AVG(margin),2) AS margin FROM order_margin WHERE is_night GROUP BY city ORDER BY margin LIMIT 1
```

## Q8 Night repeat rate %

```
  pct  customers
85.72       8968
```

```sql
SELECT ROUND(100*AVG((n>=2)::INT),2) AS pct, COUNT(*) AS customers FROM (SELECT customer_id, COUNT(*) AS n FROM orders_clean WHERE since_launch AND is_night GROUP BY customer_id)
```

## Q9 Refund rate %

```
 is_night  pct
    False 1.81
     True 2.72
```

```sql
SELECT is_night, ROUND(100*SUM(refund_amount)/SUM(gmv),2) AS pct FROM orders_clean WHERE since_launch GROUP BY is_night
```

## Q10 Duplicates removed

```
 removed
    3702
```

```sql
SELECT (SELECT COUNT(*) FROM raw_orders)-(SELECT COUNT(*) FROM dedup_orders) AS removed
```

## Q11 Raw UTC rows

```
 utc_rows
   102224
```

```sql
SELECT COUNT(*) AS utc_rows FROM raw_orders WHERE created_at LIKE '%Z'
```

## Q12 Experiment

```
experiment_group  users  night_orders  per_user  lift_pct
   free_delivery  21098       15754.0  0.746706     14.85
         control  20902       13589.0  0.650129      0.00
```

```sql
WITH n AS (SELECT customer_id, COUNT(*) AS k FROM orders_clean WHERE since_launch AND is_night GROUP BY customer_id),
g AS (SELECT experiment_group, COUNT(*) AS users, SUM(COALESCE(k,0)) AS night_orders,
      AVG(COALESCE(k,0)) AS per_user
      FROM raw_experiment_assignment LEFT JOIN n USING (customer_id) GROUP BY experiment_group)
SELECT *, ROUND(100*(per_user / MAX(per_user) FILTER (WHERE experiment_group='control') OVER () - 1),2) AS lift_pct FROM g
```