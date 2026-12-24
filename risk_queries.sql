-- 1. Monthly Approval, DPD 30+, Fraud Rate, and Net Margin by Market
WITH monthly_base AS (
    SELECT
        cohort_month,
        market,
        COUNT(*) AS total_orders,
        SUM(approved) AS approved_orders,
        SUM(CASE WHEN approved = 1 THEN dpd_30_plus ELSE 0 END) AS dpd30_orders,
        SUM(CASE WHEN approved = 1 THEN is_fraud_flag ELSE 0 END) AS fraud_orders,
        SUM(take_rate_revenue_usd) AS revenue_usd,
        SUM(credit_loss_usd) AS loss_usd,
        SUM(net_margin_usd) AS net_margin_usd
    FROM bnpl_orders
    GROUP BY cohort_month, market
)
SELECT
    cohort_month,
    market,
    total_orders,
    ROUND(100.0 * approved_orders / NULLIF(total_orders, 0), 2) AS approval_rate_pct,
    ROUND(100.0 * dpd30_orders / NULLIF(approved_orders, 0), 2) AS dpd30_rate_pct,
    ROUND(100.0 * fraud_orders / NULLIF(approved_orders, 0), 2) AS fraud_rate_pct,
    ROUND(net_margin_usd, 2) AS net_margin_usd,
    -- Month-over-month change in DPD 30+ rate (percentage points)
    ROUND(
        (100.0 * dpd30_orders / NULLIF(approved_orders, 0))
        - LAG(100.0 * dpd30_orders / NULLIF(approved_orders, 0))
            OVER (PARTITION BY market ORDER BY cohort_month),
        2
    ) AS mom_dpd30_pp_change
FROM monthly_base
ORDER BY market, cohort_month;

-- 2. Fraud Velocity Triage: Segment High-Velocity Orders (4+ orders/24h)
SELECT
    market,
    channel,
    CASE WHEN device_orders_24h >= 4 THEN 'High Velocity (4+)' ELSE 'Normal (1-3)' END AS velocity_bucket,
    COUNT(*) AS orders,
    ROUND(100.0 * AVG(is_fraud_flag), 2) AS fraud_rate_pct,
    ROUND(100.0 * AVG(CASE WHEN approved = 1 THEN dpd_30_plus END), 2) AS dpd30_rate_pct,
    ROUND(SUM(net_margin_usd), 2) AS total_net_margin_usd
FROM bnpl_orders
GROUP BY 1, 2, 3
ORDER BY market, channel, velocity_bucket;
