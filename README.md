# Zippto Night Owl — Unit Economics & A/B Experiment Analysis

An end-to-end data analysis, causal experiment evaluation, and interactive dashboard examining whether Zippto's late-night delivery service (00:00–04:00 IST) is contribution-margin positive and whether a blanket free-delivery promotion should be scaled.

**Live Dashboard:** [Streamlit App](https://zippto-night-owl-t8lvjv9nwz28fuqbemy8kk.streamlit.app)  
**Full Report:** [Final Report (PDF)](https://drive.google.com/file/d/15-CTwMg3GsXilREOqA-kvNZ8FqyTnNuu/view?usp=sharing) · [CFO Memo](report/cfo_memo.md)

---

## Executive Summary

* **Bottom Line:** Post-launch night delivery is **not contribution-margin positive**, losing **−₹21.52/order** across 29,343 night orders (compared to **+₹97.17/order** during daytime).
* **A/B Test Impact:** Free delivery increased night order frequency by **+14.85%** (+0.097 orders/user, $p < 0.001$), but the waived ₹25 fee was not offset by volume—treatment users generated **₹14.07 less total contribution per assigned user** (95% CI: −₹20.30 to −₹7.85, $p < 0.001$).
* **Novelty Decay:** The night-order lift faded steadily over the 8-week test window, dropping from **36.6% in Week 1** to **~0% in Week 8** (customer-clustered linear trend: −0.00337 night orders/user/week, $p < 0.001$).
* **Recommendation:** **Do not** expand blanket free delivery. Keep night delivery active while conducting a city-level economics review, starting with targeted fee or operating-hours tests in **Bengaluru** (closest to break-even at −₹1.77/order) using a predeclared contribution-per-assigned-user guardrail.

---

## Key Results

### 1. Post-Launch Unit Economics
Net revenue is defined as `22% × (GMV − discount) + delivery fee`. Contribution subtracts rider cost, ₹7 packaging, and fixed night store cost (₹2,300/store-night, including zero-order nights, allocated across each city's post-launch night orders).

| Segment / City | Orders | Net Rev / Order | Rider / Order | Store Cost / Order | Contribution / Order |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Night (00:00–04:00)** | 29,343 | ₹113.71 | ₹58.00 | ₹70.23 | **−₹21.52** |
| **Day (All Other Hours)** | 144,383 | ₹138.99 | ₹34.81 | ₹0.00 | **+₹97.17** |
| Bengaluru (Night) | 10,070 | — | — | ₹51.16 | **−₹1.77** |
| Mumbai (Night) | 8,973 | — | — | ₹57.42 | **−₹9.41** |
| Gurugram (Night) | 5,239 | — | — | ₹98.34 | **−₹50.65** |
| Hyderabad (Night) | 5,061 | — | — | ₹101.80 | **−₹52.14** |

### 2. Free-Delivery A/B Experiment (Intention-to-Treat)
Customer-level randomization across **21,098 Treatment** vs. **20,902 Control** users (50/50 split $\chi^2\ p = 0.339$; city balance $p = 0.493$; pre-period $\vert{}\text{SMD}\vert{} \le 0.026$).

| Metric | Free Delivery | Control | Difference (95% CI) | p-value |
| :--- | ---: | ---: | :--- | ---: |
| Night-order conversion | 21.53% | 21.18% | +0.35 pp (−0.43, +1.14) | 0.377 |
| Night orders / assigned user | 0.747 | 0.650 | **+0.097 (+14.85%)** | $1.66 \times 10^{-10}$ |
| Day orders / assigned user | 3.454 | 3.421 | +0.033 (−0.026, +0.091) | 0.275 |
| Night AOV *(conditional)* | ₹475.53 | ₹474.54 | +₹0.99 (−₹4.21, +₹6.19) | 0.708 |
| **Total contribution / user** | **₹312.02** | **₹326.09** | **−₹14.07 (−₹20.30, −₹7.85)** | $9.44 \times 10^{-6}$ |
| **Night contribution / user** | **−₹24.53** | **−₹5.45** | **−₹19.08 (−₹20.39, −₹17.78)** | $3.69 \times 10^{-178}$ |

---

## Data Cleaning Pipeline

Raw dataset: **340,249 rows** → Clean delivered analysis table: **316,981 orders** (100% positive GMV).

* **Deduplication:** Removed 1,133 exact duplicate rows and 2,569 repeated `order_id` rows (zero conflicting values on checked business fields).
* **City Normalization:** Standardized 102,359 city spelling/case variants (`BLR`/`Bangalore` → `Bengaluru`, `Bombay` → `Mumbai`, `Gurgaon` → `Gurugram`, `Hyd` → `Hyderabad`).
* **Timezone Alignment:** Converted 102,224 UTC timestamps (`Z`) to IST (+330 mins) prior to applying night-hour classification.
* **Order Filtering & Refunds:** Aggregated 10,005 non-test refund rows onto matching delivered orders (0 unmatched) and excluded 900 test orders and 8,661 cancelled orders.

Full audit counts are logged in [`report/cleaning_log.csv`](report/cleaning_log.csv).

---

## Repository Structure

```text
zippto-night-owl/
├── dashboard/
│   ├── app.py                  # Streamlit interactive dashboard
│   ├── orders.parquet          # Exported clean dataset for dashboard
│   └── requirements.txt        # Dashboard dependencies
├── sql/
│   ├── clean.sql               # Deduplication, timezone & city normalization
│   └── margin.sql              # Unit economics & night store cost allocation
├── src/
│   ├── load.py                 # Load raw CSV/JSON files into DuckDB
│   ├── inspect_data.py         # Initial schema & data inspection
│   ├── profile_data.py         # Data quality profiling
│   ├── clean.py                # Execute cleaning pipeline & log checks
│   ├── margin.py               # Compute unit economics tables
│   ├── experiment.py           # Randomization checks, Welch/clustered SEs & weekly trend
│   ├── questions.py            # Business question summary outputs
│   ├── export.py               # Export Parquet for dashboard
│   └── build_report_pdf.py     # Generate PDF report
├── report/
│   ├── final_report.pdf        # Final executive & technical report
│   ├── final_report.md         # Markdown source of final report
│   ├── cfo_memo.md             # 1-page CFO decision memo
│   ├── answer_table.md         # Verified answer table
│   ├── cleaning_log.csv        # Row-level cleaning audit log
│   └── unit_economics.csv      # Margin breakdown by city & hour band
├── Dockerfile                  # Container setup
├── render.yaml                 # Render deployment config
└── requirements.txt            # Full analysis pipeline dependencies
