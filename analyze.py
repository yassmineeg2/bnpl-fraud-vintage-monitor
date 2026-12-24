import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")
df = pd.read_csv("data/bnpl_orders.csv")

# 1. Monthly summary by market
approved = df[df["approved"] == 1].copy()
summary = (
    approved.groupby(["cohort_month", "market"])
    .agg(
        approved_orders=("order_id", "count"),
        dpd30_rate=("dpd_30_plus", "mean"),
        fraud_rate=("is_fraud_flag", "mean"),
        revenue_usd=("take_rate_revenue_usd", "sum"),
        loss_usd=("credit_loss_usd", "sum"),
        net_margin_usd=("net_margin_usd", "sum"),
    )
    .reset_index()
)
summary["dpd30_rate_pct"] = (summary["dpd30_rate"] * 100).round(2)
summary["fraud_rate_pct"] = (summary["fraud_rate"] * 100).round(2)
summary.to_csv("reports/monthly_market_summary.csv", index=False)

# Chart 1: Monthly DPD 30+ Rate by Market
plt.figure(figsize=(9, 4.5))
sns.lineplot(data=summary, x="cohort_month", y="dpd30_rate_pct", hue="market", marker="o")
plt.title("BNPL Early Delinquency (DPD 30+) Rate by Market — H1 2026")
plt.ylabel("DPD 30+ Rate (%)")
plt.xlabel("Cohort Month")
plt.tight_layout()
plt.savefig("reports/dpd30_trend_by_market.png", dpi=150)
plt.close()

# Chart 2: Policy Simulation — What if we block/step-up High Velocity (4+ orders/24h)?
df["high_velocity"] = df["device_orders_24h"] >= 4
baseline = df[df["approved"] == 1]
proposed = df[(df["approved"] == 1) & (~df["high_velocity"])]

policy_comp = pd.DataFrame({
    "Policy": ["Current Baseline", "Proposed Step-Up/Block (4+ vel/24h)"],
    "Approval Rate (%)": [
        round(df["approved"].mean() * 100, 2),
        round(((df["approved"] == 1) & (~df["high_velocity"])).mean() * 100, 2),
    ],
    "DPD 30+ Rate (%)": [
        round(baseline["dpd_30_plus"].mean() * 100, 2),
        round(proposed["dpd_30_plus"].mean() * 100, 2),
    ],
    "Fraud Rate (%)": [
        round(baseline["is_fraud_flag"].mean() * 100, 2),
        round(proposed["is_fraud_flag"].mean() * 100, 2),
    ],
    "Net Margin ($)": [
        round(baseline["net_margin_usd"].sum(), 2),
        round(proposed["net_margin_usd"].sum(), 2),
    ],
})
policy_comp.to_csv("reports/policy_comparison.csv", index=False)

# Bar chart comparing Net Margin
plt.figure(figsize=(7, 4))
sns.barplot(data=policy_comp, x="Policy", y="Net Margin ($)", palette=["#7f8c8d", "#2ecc71"])
plt.title("Net Margin Impact: Current vs. Velocity Guardrail Policy")
plt.axhline(0, color="black", linewidth=0.8)
plt.tight_layout()
plt.savefig("reports/policy_net_margin.png", dpi=150)
plt.close()

print("\n=== POLICY COMPARISON ===")
print(policy_comp.to_string(index=False))
print("\nCharts saved in reports/")
