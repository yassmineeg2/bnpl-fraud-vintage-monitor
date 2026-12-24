import numpy as np
import pandas as pd

np.random.seed(42)

n_orders = 25000
markets = ["KSA", "UAE", "Kuwait"]
market_probs = [0.55, 0.30, 0.15]
channels = ["App", "Web"]

dates = pd.date_range("2026-01-01", "2026-06-30", freq="D")
order_dates = np.random.choice(dates, size=n_orders)

df = pd.DataFrame({
    "order_id": [f"ORD-{i:06d}" for i in range(1, n_orders + 1)],
    "customer_id": [f"CUST-{np.random.randint(1, 14000):05d}" for _ in range(n_orders)],
    "order_date": pd.to_datetime(order_dates),
    "market": np.random.choice(markets, size=n_orders, p=market_probs),
    "channel": np.random.choice(channels, size=n_orders, p=[0.72, 0.28]),
    "order_amount_usd": np.round(np.random.lognormal(mean=4.6, sigma=0.55, size=n_orders), 2),
    "is_new_customer": np.random.choice([0, 1], size=n_orders, p=[0.62, 0.38]),
    "device_orders_24h": np.random.poisson(lam=1.2, size=n_orders) + 1,
})

# Cohort month
df["cohort_month"] = df["order_date"].dt.to_period("M").astype(str)

# Inject a realistic promo-week fraud spike in Kuwait in May 2026 (Web + high velocity)
promo_spike = (
    (df["market"] == "Kuwait")
    & (df["cohort_month"] == "2026-05")
    & (df["channel"] == "Web")
    & (df["is_new_customer"] == 1)
)
df.loc[promo_spike, "device_orders_24h"] += np.random.randint(2, 6, size=promo_spike.sum())

# Fraud probability (driven by velocity, new customer, web, and Kuwait promo spike)
fraud_logit = (
    -4.5
    + 0.75 * (df["device_orders_24h"] >= 4).astype(int)
    + 0.55 * df["is_new_customer"]
    + 0.35 * (df["channel"] == "Web").astype(int)
    + 1.60 * promo_spike.astype(int)
)
fraud_prob = 1 / (1 + np.exp(-fraud_logit))
df["is_fraud_flag"] = (np.random.rand(n_orders) < fraud_prob).astype(int)

# Approval decision (simulate existing basic rule: decline very high velocity)
df["approved"] = (df["device_orders_24h"] <= 6).astype(int)

# Early payment default (DPD 30+) only for approved orders
# Slightly higher base risk in KSA for new customers
dpd_logit = (
    -2.9
    + 0.85 * df["is_new_customer"]
    + 0.25 * (df["market"] == "KSA").astype(int)
    + 1.80 * df["is_fraud_flag"]
    + 0.002 * df["order_amount_usd"]
)
dpd_prob = 1 / (1 + np.exp(-dpd_logit))
df["dpd_30_plus"] = np.where(
    df["approved"] == 1,
    (np.random.rand(n_orders) < dpd_prob).astype(int),
    0,
)

# Unit economics (synthetic): 4.5% take rate, 65% LGD on defaulted orders
df["take_rate_revenue_usd"] = np.where(df["approved"] == 1, df["order_amount_usd"] * 0.045, 0.0)
df["credit_loss_usd"] = np.where(
    (df["approved"] == 1) & (df["dpd_30_plus"] == 1),
    df["order_amount_usd"] * 0.65,
    0.0,
)
df["net_margin_usd"] = df["take_rate_revenue_usd"] - df["credit_loss_usd"]

df.to_csv("data/bnpl_orders.csv", index=False)
print(f"Saved {len(df):,} rows to data/bnpl_orders.csv")
