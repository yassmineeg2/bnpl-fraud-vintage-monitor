# Executive Risk Memo — Multi-Market BNPL Fraud & Vintage Review (H1 2026)

## Situation
A review of 25,000 synthetic BNPL orders across KSA, UAE, and Kuwait identified elevated early delinquency (DPD 30+ at **11.35%**) and fraud (**1.72%**) under a near-universal approval baseline (**99.77%**).

## Root Cause
- **Fraud & velocity:** High-velocity orders (`device_orders_24h >= 4`) concentrate abuse—most notably around promo-period Web onboarding in Kuwait.
- **Structural unit economics:** Applying a step-up/block rule on 4+ velocity orders reduces fraud to **1.41%** and improves net margin by **+$14,781.60** (-$101,229.39 to -$86,447.79), **but net margin remains negative**. Velocity controls alone cannot rescue an underwater credit book when baseline DPD 30+ exceeds 11% against a 4.5% take rate and 65% LGD.

## Recommendation
1. **Short-term guardrail (10% holdout / champion-challenger):** Deploy step-up verification on 4+ velocity orders (especially new-customer Web traffic) rather than a permanent blanket block, tracking false-positive declines and checkout conversion.
2. **Structural credit fix:** Pair velocity triage with risk-based cutoffs/limits (as modeled in `bnpl-limit-cutoff-optimizer`), re-check LGD/recovery assumptions, and review market-specific pricing/take rates before scaling promo volume.

## Key Metrics to Monitor Daily
- Approval rate by market & channel (App vs. Web)
- Early-payment default (EPD) / DPD 30+ vintage curves
- Fraud flag rate & step-up pass rate
- Net margin per approved order & holdout lift
