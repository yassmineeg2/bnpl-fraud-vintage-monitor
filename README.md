# BNPL Fraud & Vintage Monitor

**[Live Interactive Dashboard](https://bnpl-fraud-monitor.streamlit.app/)**

Multi-market BNPL fraud triage, vintage monitoring, and unit-economics policy simulation across **KSA, UAE, and Kuwait** using SQL (PostgreSQL), Python, and Streamlit.

## Key Takeaway
Blocking/stepping-up high-velocity orders (4+ orders/24h) cuts fraud from **1.72%** to **1.41%** and improves net margin by **+$14,781.60**, **but net margin remains negative** (-$86,447.79), showing that velocity rules must be paired with credit cutoff/limit optimization and pricing checks.

## Policy Comparison

| Policy | Approval Rate (%) | DPD 30+ Rate (%) | Fraud Rate (%) | Net Margin ($) |
|---|---:|---:|---:|---:|
| Current Baseline | 99.77 | 11.35 | 1.72 | -101,229.39 |
| Proposed Step-Up/Block (4+ vel/24h) | 87.46 | 11.15 | 1.41 | -86,447.79 |

## Visuals
![DPD 30+ Trend by Market](reports/dpd30_trend_by_market.png)
![Policy Net Margin Impact](reports/policy_net_margin.png)

## Repo Structure
- `app.py` — Interactive Streamlit dashboard with live market, channel, customer-segment, and velocity-cutoff filters.
- `src/generate_data.py` — Generates 25,000 synthetic BNPL orders with a Kuwait May Web promo velocity spike.
- `sql/risk_queries.sql` — CTEs, `LAG()` window functions for MoM DPD 30+ shifts, and velocity triage queries.
- `src/analyze.py` — Computes market summaries, policy impact, and exports charts/CSVs to `reports/`.
- `reports/executive_memo.md` — Concise stakeholder readout and rollout recommendation.

## Data & Limitations
Synthetic dataset generated for portfolio demonstration of SQL risk querying, vintage/velocity triage, and unit-economics trade-offs; figures do not represent live Tabby metrics.
