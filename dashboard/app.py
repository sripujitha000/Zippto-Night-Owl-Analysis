
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto — Night Owl Analytics")
st.caption("Business performance analysis | Night delivery launched 28 September 2026")

# -------------------------------------------------
# LOAD DATA
# -------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_DIR / "data" / "processed"

orders_file = DATA_PATH / "orders_cleaned.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(orders_file)
    df["created_ist"] = pd.to_datetime(
        df["created_ist"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

    df["hour"] = df["created_ist"].dt.hour
    df["period"] = df["hour"].apply(
        lambda x: "Night" if x < 4 else "Day"
    )

    launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

    df = df[
        (df["status"] == "DELIVERED")
        & (df["is_test"] == False)
        & (df["created_ist"] >= launch_date)
    ].copy()

    return df

try:
    orders = load_data()
except FileNotFoundError:
    st.error(
        "Cleaned data not found. Please run clean_data.py first."
    )
    st.stop()

# -------------------------------------------------
# KPI METRICS
# -------------------------------------------------

total_orders = len(orders)
night_orders = (orders["period"] == "Night").sum()
day_orders = (orders["period"] == "Day").sum()

night_share = night_orders / total_orders * 100

night_aov = orders.loc[
    orders["period"] == "Night", "gmv"
].mean()

day_aov = orders.loc[
    orders["period"] == "Day", "gmv"
].mean()

night_ontime = (
    orders.loc[
        orders["period"] == "Night", "delivered_minutes"
    ]
    <= orders.loc[
        orders["period"] == "Night", "promised_minutes"
    ]
).mean() * 100

day_ontime = (
    orders.loc[
        orders["period"] == "Day", "delivered_minutes"
    ]
    <= orders.loc[
        orders["period"] == "Day", "promised_minutes"
    ]
).mean() * 100

# -------------------------------------------------
# KPI DISPLAY
# -------------------------------------------------

st.subheader("Business Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Night Orders", f"{night_orders:,}")
c3.metric("Night Order Share", f"{night_share:.2f}%")
c4.metric("Day Orders", f"{day_orders:,}")

st.divider()

# -------------------------------------------------
# NIGHT VS DAY ANALYSIS
# -------------------------------------------------

st.subheader("Night vs Day Performance")

left, right = st.columns(2)

with left:
    aov_data = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Average Order Value": [day_aov, night_aov]
    })

    fig = px.bar(
        aov_data,
        x="Period",
        y="Average Order Value",
        color="Period",
        title="Average Order Value",
        text_auto=".2f"
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    ontime_data = pd.DataFrame({
        "Period": ["Day", "Night"],
        "On-time Delivery (%)": [day_ontime, night_ontime]
    })

    fig = px.bar(
        ontime_data,
        x="Period",
        y="On-time Delivery (%)",
        color="Period",
        title="On-time Delivery Performance",
        text_auto=".2f"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# -------------------------------------------------
# CITY-WISE NIGHT ORDERS
# -------------------------------------------------

st.subheader("Night Orders by City")

city_data = (
    orders[orders["period"] == "Night"]
    .groupby("city")
    .size()
    .reset_index(name="Night Orders")
    .sort_values("Night Orders", ascending=False)
)

fig = px.bar(
    city_data,
    x="city",
    y="Night Orders",
    color="city",
    title="Night Orders by City",
    text_auto=True
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------
# CITY-WISE NIGHT CONTRIBUTION
# -------------------------------------------------

st.subheader("Night Contribution Margin by City")

contribution_data = pd.DataFrame({
    "City": ["Hyderabad", "Gurugram", "Mumbai", "Bengaluru"],
    "Contribution per Night Order": [-56.49, -55.24, -13.36, -5.61]
})

fig = px.bar(
    contribution_data,
    x="City",
    y="Contribution per Night Order",
    color="City",
    title="Contribution per Night Order (₹)",
    text_auto=".2f"
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------
# REFUND RATE
# -------------------------------------------------

st.subheader("Refund Rate Comparison")

refund_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Refund Rate (%)": [1.81, 2.72]
})

fig = px.bar(
    refund_data,
    x="Period",
    y="Refund Rate (%)",
    color="Period",
    text_auto=".2f",
    title="Refund Rate: Day vs Night"
)

st.plotly_chart(fig, use_container_width=True)

# -------------------------------------------------
# EXPERIMENT RESULTS
# -------------------------------------------------

st.subheader("Free Delivery Experiment")

experiment_data = pd.DataFrame({
    "Group": ["Control", "Free Delivery"],
    "Orders per Assigned User": [0.6501, 0.7467]
})

fig = px.bar(
    experiment_data,
    x="Group",
    y="Orders per Assigned User",
    color="Group",
    text_auto=".4f",
    title="Night Orders per Assigned User"
)

st.plotly_chart(fig, use_container_width=True)

st.success(
    "Dashboard loaded successfully! "
    "Data reflects cleaned delivered orders since launch."
)

st.caption(
    "Prepared as part of the Zippto Night Owl Data Analyst project."
)
