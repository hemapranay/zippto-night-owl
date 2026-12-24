import duckdb, numpy as np, pandas as pd
from scipy import stats
import statsmodels.formula.api as smf

con = duckdb.connect("data/clean/zippto.duckdb", read_only=True)
u = con.execute("""
WITH pre AS (SELECT customer_id, COUNT(*) AS pre_orders, SUM(gmv) AS pre_gmv
             FROM orders_clean WHERE NOT since_launch GROUP BY 1),
post AS (SELECT customer_id,
    COUNT(*) FILTER (WHERE is_night) AS night_orders,
    COUNT(*) FILTER (WHERE NOT is_night) AS day_orders,
    COUNT(*) AS all_orders,
    SUM(margin) FILTER (WHERE is_night) AS night_margin,
    SUM(margin) AS total_margin,
    SUM(gmv) FILTER (WHERE is_night) AS night_gmv,
    SUM(gmv) AS total_gmv
  FROM order_margin GROUP BY 1)
SELECT a.customer_id, (a.experiment_group='free_delivery')::INT AS t, c.city,
  date_diff('day', CAST(c.signup_date AS DATE), DATE '2026-09-28') AS tenure,
  pre.* EXCLUDE (customer_id), post.* EXCLUDE (customer_id)
FROM raw_experiment_assignment a
JOIN raw_customers c USING (customer_id)
LEFT JOIN pre USING (customer_id)
LEFT JOIN post USING (customer_id)""").df().fillna(0)
u["converted"] = (u.night_orders > 0).astype(int)
u["any_converted"] = (u.all_orders > 0).astype(int)
T, C = u[u.t == 1], u[u.t == 0]

print("1. RANDOMISATION")
print("users: free", len(T), "control", len(C), "| split p =", round(stats.chisquare([len(T), len(C)]).pvalue, 4))
print("city p =", round(stats.chi2_contingency(pd.crosstab(u.city, u.t)).pvalue, 4))
for m in ["tenure", "pre_orders", "pre_gmv"]:
    smd = (T[m].mean() - C[m].mean()) / np.sqrt((T[m].var() + C[m].var()) / 2)
    print(m, "standardised difference =", round(smd, 4))

print("\n2. EFFECT PER ASSIGNED USER")
for m in ["any_converted", "converted", "all_orders", "night_orders", "day_orders", "night_margin", "total_margin"]:
    a, b = T[m].mean(), C[m].mean()
    se = np.sqrt(T[m].var()/len(T) + C[m].var()/len(C))
    p = stats.ttest_ind(T[m], C[m], equal_var=False).pvalue
    print(f"{m}: free={a:.4f} control={b:.4f} diff={a-b:.4f} "
          f"95% CI [{a-b-1.96*se:.4f}, {a-b+1.96*se:.4f}] p={p:.3g}")

print("\n3. ORDER-LEVEL AOV AND CONTRIBUTION (clustered by user)")
o = con.execute("""SELECT customer_id, (experiment_group='free_delivery')::INT AS t,
    gmv, delivery_fee, margin
    FROM order_margin JOIN raw_experiment_assignment USING (customer_id)
    WHERE is_night""").df()
g = pd.factorize(o.customer_id)[0]
for m in ["gmv", "margin"]:
    r = smf.ols(f"{m} ~ t", o).fit(cov_type="cluster", cov_kwds={"groups": g})
    lo, hi = r.conf_int().loc["t"]
    print(f"{m}: control={r.params['Intercept']:.2f} diff={r.params['t']:.2f} "
          f"95% CI [{lo:.2f}, {hi:.2f}] p={r.pvalues['t']:.3g}")

print("\n4. NOVELTY: night orders per user by week")
w = con.execute("""
WITH weeks AS (SELECT unnest(range(1,9)) AS week),
n AS (SELECT customer_id,
        date_diff('day', DATE '2026-09-28', CAST(created_ist AS DATE))//7+1 AS week,
        COUNT(*) AS k
      FROM order_margin WHERE is_night GROUP BY 1,2)
SELECT customer_id, (experiment_group='free_delivery')::INT AS t, week, COALESCE(k,0) AS k
FROM raw_experiment_assignment CROSS JOIN weeks
LEFT JOIN n USING (customer_id, week)""").df()
tab = w.groupby(["week", "t"]).k.mean().unstack()
tab.columns = ["control", "free"]
tab["lift_pct"] = 100 * (tab.free / tab.control - 1)
print(tab.round(4).to_string())
r = smf.ols("k ~ t * week", w).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(w.customer_id)[0]})
print("change in effect per week:", round(r.params["t:week"], 5), "p =", f"{r.pvalues['t:week']:.3g}")
