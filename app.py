import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="BNPL Fraud & Vintage Monitor",
    page_icon="📊",
    layout="wide",
)

@st.cache_data
def load_data():
    df = pd.read_csv("data/bnpl_orders.csv")
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df

df = load_data()

# --- Sidebar Filters ---
st.sidebar.header("Filters & Policy Controls")

markets = st.sidebar.multiselect(
    "Market",
    options=sorted(df["market"].unique()),
    default=sorted(df["market"].unique()),
)
channels = st.sidebar.multiselect(
    "Channel",
    options=sorted(df["channel"].unique()),
    default=sorted(df["channel"].unique()),
)
customer_filter = st.sidebar.radio(
    "Customer Segment",
    options=["All Customers", "New Only", "Returning Only"],
)
vel_cutoff = st.sidebar.slider(
    "Simulated Velocity Guardrail (block/step-up orders >= N in 24h)",
    min_value=2,
    max_value=8,
    value=4,
)

# Apply filters
filtered = df[df["market"].isin(markets) & df["channel"].isin(channels)].copy()
if customer_filter == "New Only":
    filtered = filtered[filtered["is_new_customer"] == 1]
elif customer_filter == "Returning Only":
    filtered = filtered[filtered["is_new_customer"] == 0]

if filtered.empty:
    st.warning("No orders match the selected filters. Select at least one Market and Channel.")
    st.stop()

# Baseline vs. Simulated Policy
baseline = filtered[filtered["approved"] == 1]
proposed = filtered[(filtered["approved"] == 1) & (filtered["device_orders_24h"] < vel_cutoff)]

# --- Header ---
st.title("BNPL Multi-Market Fraud & Vintage Monitor")
st.caption(
    "Interactive risk dashboard built on 25,000 synthetic BNPL orders across KSA, UAE, and Kuwait. "
    "Use the sidebar to test velocity guardrails and inspect unit-economics trade-offs."
)

# --- KPI Row ---
col1, col2, col3, col4 = st.columns(4)

base_app = filtered["approved"].mean() * 100
prop_app = ((filtered["approved"] == 1) & (filtered["device_orders_24h"] < vel_cutoff)).mean() * 100
base_dpd = baseline["dpd_30_plus"].mean() * 100 if len(baseline) else 0
prop_dpd = proposed["dpd_30_plus"].mean() * 100 if len(proposed) else 0
base_fraud = baseline["is_fraud_flag"].mean() * 100 if len(baseline) else 0
prop_fraud = proposed["is_fraud_flag"].mean() * 100 if len(proposed) else 0
base_margin = baseline["net_margin_usd"].sum()
prop_margin = proposed["net_margin_usd"].sum()

col1.metric("Approval Rate (Proposed)", f"{prop_app:.2f}%", f"{prop_app - base_app:+.2f} pp vs baseline")
col2.metric("DPD 30+ Rate (Proposed)", f"{prop_dpd:.2f}%", f"{prop_dpd - base_dpd:+.2f} pp", delta_color="inverse")
col3.metric("Fraud Rate (Proposed)", f"{prop_fraud:.2f}%", f"{prop_fraud - base_fraud:+.2f} pp", delta_color="inverse")
col4.metric("Net Margin (Proposed)", f"${prop_margin:,.2f}", f"${prop_margin - base_margin:+,.2f} vs baseline")

st.divider()

# --- Charts Row ---
left, right = st.columns(2)

with left:
    st.subheader("Monthly DPD 30+ Rate by Market")
    monthly = (
        baseline.groupby(["cohort_month", "market"])
        .agg(dpd30_rate=("dpd_30_plus", "mean"), fraud_rate=("is_fraud_flag", "mean"))
        .reset_index()
    )
    monthly["dpd30_rate_pct"] = (monthly["dpd30_rate"] * 100).round(2)
    fig_trend = px.line(
        monthly,
        x="cohort_month",
        y="dpd30_rate_pct",
        color="market",
        markers=True,
        labels={"cohort_month": "Cohort Month", "dpd30_rate_pct": "DPD 30+ Rate (%)", "market": "Market"},
    )
    st.plotly_chart(fig_trend, width="stretch")

with right:
    st.subheader("Policy Impact: Net Margin ($)")
    policy_df = pd.DataFrame({
        "Policy": ["Current Baseline", f"Velocity Guardrail (>= {vel_cutoff})"],
        "Net Margin ($)": [round(base_margin, 2), round(prop_margin, 2)],
    })
    fig_bar = px.bar(
        policy_df,
        x="Policy",
        y="Net Margin ($)",
        color="Policy",
        color_discrete_sequence=["#7f8c8d", "#2ecc71"],
        text_auto=",.0f",
    )
    fig_bar.update_layout(showlegend=False)
    st.plotly_chart(fig_bar, width="stretch")

# --- Data Preview ---
st.subheader("Filtered Orders Sample")
st.dataframe(filtered.head(100), width="stretch")
