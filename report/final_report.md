# Zippto Night Owl: are late-night orders making or losing money?

## Executive result

Night delivery is not contribution-margin positive overall in the post-launch period. Average night contribution is **−₹21.52 per order**, compared with **+₹97.17** for daytime orders. Free delivery increased night ordering, but the incremental orders did not make up for the delivery-fee revenue given up: treatment users generated **₹14.07 less total contribution per assigned user** over the experiment period (95% CI −₹20.30 to −₹7.85).

## Data and cleaning

The raw file contains 340,249 rows. Cleaning first removes 1,133 exact duplicate rows, then removes 2,569 further duplicate order-ID rows, leaving 336,547 unique order records. No duplicate order IDs disagreed on the checked business fields. The delivered, non-test analysis table contains 316,981 orders.

| Issue | Rows affected | Fix and resulting check |
|---|---:|---|
| Exact duplicate rows | 1,133 | Keep distinct raw rows; 339,116 remain. |
| Repeated order IDs after exact deduplication | 2,569 | Keep one deterministic row per order ID; 336,547 remain. No conflicting duplicate IDs on checked fields. |
| City spelling/case variants | 102,359 | Map BLR/Bangalore/Bengaluru variants to Bengaluru; Bombay to Mumbai; Gurgaon to Gurugram; Hyd to Hyderabad. Zero unmapped rows remain. |
| UTC timestamps ending in `Z` | 102,224 | Add 330 minutes to UTC timestamps; treat other source timestamps as IST. Night classification is applied only after normalization. |
| Refund rows | 10,005 non-test rows | Their negative GMV is aggregated as a positive `refund_amount` on the matching delivered order; they are not counted as delivered orders. Zero unmatched refunds remain. |
| Test orders | 900 | Exclude from clean delivered orders. |
| Cancelled orders | 8,661 | Exclude from clean delivered orders. |

The raw data had 321,328 delivered rows before cleaning. After deduplication, test, refund, and cancelled rows are removed or handled, 316,981 delivered orders remain. Delivered GMV is positive for every row in the cleaned table. The generated counts and checks are in [`cleaning_log.csv`](cleaning_log.csv).

## Contribution margin

The supplied cost sheet defines net revenue as 22% of (GMV − discount) plus delivery fee. Per-order contribution is net revenue minus rider cost, ₹7 packaging, and night store cost. The night store cost is ₹2,300 per night-enabled store per night after launch. Each city's entire scheduled store-night cost is included, including nights with no order; the total is spread over that city's post-launch night orders. Store cost is zero for day orders.

| Period | Orders | Net revenue/order | Rider/order | Packaging/order | Store/order | Contribution/order |
|---|---:|---:|---:|---:|---:|---:|
| Night, 00–04 | 29,343 | ₹113.71 | ₹58.00 | ₹7.00 | ₹70.23 | **−₹21.52** |
| Day, all other hours | 144,383 | ₹138.99 | ₹34.81 | ₹7.00 | ₹0.00 | **₹97.17** |

| City | Night orders | Night store cost/order | Night contribution/order |
|---|---:|---:|---:|
| Bengaluru | 10,070 | ₹51.16 | −₹1.77 |
| Mumbai | 8,973 | ₹57.42 | −₹9.41 |
| Gurugram | 5,239 | ₹98.34 | −₹50.65 |
| Hyderabad | 5,061 | ₹101.80 | **−₹52.14** |

Margin by city and hour band, including 04–06 and 22–24, is in [`unit_economics.csv`](unit_economics.csv). The overall night result is negative; Bengaluru is close to break-even while Hyderabad and Gurugram are the largest concerns.

## Experiment readout

Assignment is at customer level: 21,098 free-delivery users and 20,902 controls. The arm split is consistent with 50/50 random assignment (chi-square p=0.339); city mix is balanced (p=0.493). Pre-period orders and GMV and customer tenure have small standardized differences (absolute SMD ≤0.026).

Effects are free delivery minus control. User-level intervals use Welch standard errors; order-level AOV intervals cluster by customer. The assignment population is the denominator, including users with zero orders.

| Outcome | Free delivery | Control | Difference (95% CI) | p-value |
|---|---:|---:|---:|---:|
| Any-order conversion | 89.50% | 89.46% | +0.04 pp (−0.55, +0.63 pp) | 0.891 |
| Night-order conversion | 21.53% | 21.18% | +0.35 pp (−0.43, +1.14 pp) | 0.377 |
| All orders per assigned user | 4.201 | 4.071 | +0.129 (+0.064, +0.195) | 0.000115 |
| Night orders per assigned user | 0.747 | 0.650 | +0.097 (+0.067, +0.126), **+14.85%** | 1.66e-10 |
| Day orders per assigned user | 3.454 | 3.421 | +0.033 (−0.026, +0.091) | 0.275 |
| Night AOV (GMV/order) | ₹475.53 | ₹474.54 | +₹0.99 (−₹4.21, +₹6.19) | 0.708 |
| Total contribution per assigned user | ₹312.02 | ₹326.09 | **−₹14.07 (−₹20.30, −₹7.85)** | 9.44e-06 |
| Night contribution per assigned user | −₹24.53 | −₹5.45 | **−₹19.08 (−₹20.39, −₹17.78)** | 3.69e-178 |

Free delivery's per-night-order margin effect is −₹24.47 (95% CI −₹26.01 to −₹22.94), almost exactly the ₹25 delivery fee waived. This is a treatment effect on orders observed in each arm; AOV is conditional on placing a night order, so it is descriptive and should not be read as a randomized effect on a fixed group of orders.

The night-order frequency lift declines across the eight launch weeks: 36.6%, 27.2%, 12.0%, 14.4%, 10.2%, 12.5%, 7.5%, and approximately 0% in week 8. A customer-clustered linear trend test finds a negative change in the treatment effect of about 0.00337 night orders per assigned user per week (p<0.001). This is evidence of a fading novelty/promotion response, though it does not establish what happens after eight weeks.

## Decision and risks

Keep night delivery available only with a city-level economics review and test targeted operational changes before extending or broadening the free-delivery offer. Orders have meaningful habit signals, but night delivery loses money on average and the tested fee waiver worsens contribution. A concise decision memo is in [`cfo_memo.md`](cfo_memo.md).

Key risks: the test ran for eight weeks and the late-week lift approached zero; current data may not identify longer-term retention; AOV comparisons condition on ordering; the cost model uses the supplied fixed per-store-night cost and does not include any unprovided overhead; and the arm-specific margin difference is heavily driven by the waived delivery fee. Randomization checks support balance on observed fields but cannot rule out data or execution issues.

## AI judgment

AI assistance helped draft and organize the SQL/Python analysis and turn outputs into a readable report. The numeric results were checked against DuckDB query outputs and the saved answer table. One analysis mistake was caught during that review: the first experiment margin outcome omitted night-store cost. The user-level experiment query now uses the same `order_margin.margin` field as the business answers, and the reported experiment results were rerun. AI-generated interpretations remain tied to the documented definitions and should be reviewed against the original cost sheet and experiment design.

## CFO memo

**Decision:** Keep the service available while testing targeted changes by city; do not expand the blanket free-delivery offer. Night demand is real, but the current unit economics do not support broad subsidization.

**Evidence**

1. Across 29,343 post-launch night orders, average contribution is **−₹21.52/order**, versus **+₹97.17/order** in daytime. The largest city losses are Hyderabad (−₹52.14/night order) and Gurugram (−₹50.65); Bengaluru is near break-even (−₹1.77).
2. Free delivery increased night orders by **14.85% per assigned user** (0.747 vs 0.650; 95% CI for the difference +0.067 to +0.126; p<0.001). But total contribution fell **₹14.07 per assigned user** (95% CI −₹20.30 to −₹7.85; p<0.001), and the night contribution effect fell ₹19.08/user.
3. The night frequency lift faded from **36.6% in week 1 to approximately zero in week 8**. Night AOV was essentially unchanged (₹475.53 vs ₹474.54; p=0.708), and no significant day-frequency lift appeared.

**Risks and next step:** The experiment covers eight weeks, so it cannot establish long-term habit value. AOV is conditional on ordering. The supplied margin model excludes overhead not present in the cost sheet. Validate store-level utilization and cost assumptions, then test a targeted fee or operating-hours change in Bengaluru first and use a predeclared contribution-per-assigned-user guardrail. Reassess after a full follow-up window before scaling.
