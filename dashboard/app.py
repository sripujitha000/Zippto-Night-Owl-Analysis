
import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------------------------------
# PAGE CONFIGURATION
# -------------------------------------------------

st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

st.title("🌙 Zippto — Night Owl Analytics")
st.caption(
    "Business performance analysis | "
    "Night delivery launched 28 September 2026"
)

st.info(
    "This dashboard presents aggregated results from the "
    "cleaned 16-week analysis. No individual customer or "
    "order records are displayed."
)

# -------------------------------------------------
# VERIFIED AGGREGATE RESULTS
# -------------------------------------------------

# Since-launch delivered orders
total_orders = 173726
night_orders = 29343
day_orders = 144383
night_share = 16.89

# Average order value
aov_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Average Order Value (₹)": [575.30, 475.08]
})

# On-time delivery
ontime_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "On-time Delivery (%)": [66.58, 80.31]
})

# Net GMV by city
city_gmv = pd.DataFrame({
    "City": [
        "Bengaluru", "Mumbai", "Gurugram", "Hyderabad"
    ],
    "Net GMV (₹)": [
        32123771.74, 29164027.49,
        17017372.66, 16815852.52
    ]
})

# Night orders by city
city_orders = pd.DataFrame({
    "City": [
        "Bengaluru", "Mumbai", "Gurugram", "Hyderabad"
    ],
    "Night Orders": [10070, 8973, 5239, 5061]
})

# Contribution per night order by city
contribution_data = pd.DataFrame({
    "City": [
        "Hyderabad", "Gurugram", "Mumbai", "Bengaluru"
    ],
    "Contribution per Night Order (₹)": [
        -56.49, -55.24, -13.36, -5.61
    ]
})

# Contribution by period
period_contribution = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Final Contribution (₹)": [
        13699481.55, -751693.05
    ],
    "Contribution per Order (₹)": [
        94.88, -25.62
    ]
})

# Refund rate
refund_data = pd.DataFrame({
    "Period": ["Day", "Night"],
    "Refund Rate (%)": [1.81, 2.72]
})

# Repeat customer results
repeat_data = pd.DataFrame({
    "Metric": [
        "Customers with at least 1 night order",
        "Customers with at least 2 night orders"
    ],
    "Customers": [8968, 7687]
})

# Experiment results
experiment_data = pd.DataFrame({
    "Group": ["Control", "Free Delivery"],
    "Orders per Assigned User": [0.6501, 0.7467]
})

# -------------------------------------------------
# BUSINESS OVERVIEW
# -------------------------------------------------

st.header("Business Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Delivered Orders", f"{total_orders:,}")
c2.metric("Night Orders", f"{night_orders:,}")
c3.metric("Night Order Share", f"{night_share:.2f}%")
c4.metric("Day Orders", f"{day_orders:,}")

st.divider()

# -------------------------------------------------
# NIGHT VS DAY PERFORMANCE
# -------------------------------------------------

st.header("Night vs Day Performance")

left, right = st.columns(2)

with left:
    fig = px.bar(
        aov_data,
        x="Period",
        y="Average Order Value (₹)",
        color="Period",
        text_auto=".2f",
        title="Average Order Value"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        ontime_data,
        x="Period",
        y="On-time Delivery (%)",
        color="Period",
        text_auto=".2f",
        title="On-time Delivery Performance"
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# -------------------------------------------------
# CITY PERFORMANCE
# -------------------------------------------------

st.header("City-wise Business Performance")

left, right = st.columns(2)

with left:
    fig = px.bar(
        city_gmv,
        x="City",
        y="Net GMV (₹)",
        color="City",
        title="Net GMV by City",
        text_auto=",.0f"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        city_orders,
        x="City",
        y="Night Orders",
        color="City",
        title="Night Orders by City",
        text_auto=True
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# -------------------------------------------------
# CONTRIBUTION ANALYSIS
# -------------------------------------------------

st.header("Contribution Margin Analysis")

left, right = st.columns(2)

with left:
    fig = px.bar(
        period_contribution,
        x="Period",
        y="Contribution per Order (₹)",
        color="Period",
        text_auto=".2f",
        title="Contribution per Order"
    )
    st.plotly_chart(fig, use_container_width=True)

with right:
    fig = px.bar(
        contribution_data,
        x="City",
        y="Contribution per Night Order (₹)",
        color="City",
        text_auto=".2f",
        title="Night Contribution per Order by City"
    )
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(
    period_contribution,
    use_container_width=True,
    hide_index=True
)

st.divider()

# -------------------------------------------------
# REFUND ANALYSIS
# -------------------------------------------------

st.header("Refund Rate Comparison")

fig = px.bar(
    refund_data,
    x="Period",
    y="Refund Rate (%)",
    color="Period",
    text_auto=".2f",
    title="Refund Rate: Day vs Night"
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# -------------------------------------------------
# REPEAT CUSTOMER ANALYSIS
# -------------------------------------------------

st.header("Night Customer Retention")

st.metric(
    "Night Repeat Customer Rate",
    "85.72%"
)

st.dataframe(
    repeat_data,
    use_container_width=True,
    hide_index=True
)

st.divider()

# -------------------------------------------------
# FREE DELIVERY EXPERIMENT
# -------------------------------------------------

st.header("Free Delivery Experiment")

fig = px.bar(
    experiment_data,
    x="Group",
    y="Orders per Assigned User",
    color="Group",
    text_auto=".4f",
    title="Night Orders per Assigned User"
)

st.plotly_chart(fig, use_container_width=True)

st.metric(
    "Observed Order Lift",
    "+14.85%"
)

st.caption(
    "Observed experiment difference was statistically significant. "
    "Profitability should be evaluated before scaling free delivery."
)

# -------------------------------------------------
# CONCLUSION
# -------------------------------------------------

st.divider()

st.header("Key Business Insight")

st.warning(
    "Night delivery has demand and better on-time performance, "
    "but its final contribution is negative at ₹25.62 per order. "
    "Review fixed costs, refunds and city-level profitability "
    "before expanding the initiative."
)

st.success("Dashboard loaded successfully!")

st.caption(
    "Prepared as part of the Zippto Night Owl Data Analyst project."
)
