
import pandas as pd
import os

print("Starting Zippto data cleaning...")

# Step 1: Read original dataset
orders = pd.read_csv("data/raw/orders.csv")

print("\nOriginal rows:", len(orders))

# Step 2: Check duplicate order IDs
duplicate_count = orders["order_id"].duplicated().sum()

print("Duplicate order rows:", duplicate_count)

# Step 3: Standardise city names
city_mapping = {
    "blr": "Bengaluru",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad"
}

orders["city"] = (
    orders["city"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map(city_mapping)
)

print("\nCity standardisation completed.")

# Step 4: Show cleaned city names
print("\nCity counts:")
print(orders["city"].value_counts(dropna=False))

print("\nInitial cleaning checks completed.")

# Step 5: Convert timestamps to IST

raw_time = orders["created_at"].astype(str)

# Identify UTC timestamps
utc_mask = raw_time.str.endswith("Z")

print("\nUTC timestamp rows:", utc_mask.sum())
print("IST timestamp rows:", (~utc_mask).sum())

# Create a timezone-aware IST column
orders["created_ist"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

# Convert UTC timestamps to IST
orders.loc[utc_mask, "created_ist"] = (
    pd.to_datetime(
        raw_time[utc_mask],
        utc=True
    ).dt.tz_convert("Asia/Kolkata")
)

# Keep local timestamps as IST
orders.loc[~utc_mask, "created_ist"] = (
    pd.to_datetime(
        raw_time[~utc_mask],
        format="mixed"
    ).dt.tz_localize("Asia/Kolkata")
)

print("\nTimestamp conversion completed.")

print("\nOriginal and converted timestamps:")
print(
    orders[["created_at", "created_ist"]].head(10)
)

print("\nMissing converted timestamps:",
      orders["created_ist"].isna().sum())

# Step 6: Investigate duplicate orders

print("\n===== DUPLICATE ANALYSIS =====")

duplicate_rows = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

# Count how many records exist for each duplicated order ID
duplicate_sizes = duplicate_rows.groupby("order_id").size()

print("\nNumber of duplicated order IDs:")
print(len(duplicate_sizes))

print("\nNumber of rows involved in duplicates:")
print(len(duplicate_rows))

print("\nDuplicate group sizes:")
print(duplicate_sizes.value_counts().sort_index())

# Check which systems recorded duplicate orders
print("\nDuplicate records by source system:")
print(duplicate_rows["source_system"].value_counts())

# Display five complete examples
print("\nFive duplicate order examples:")

for order_id in duplicate_sizes.index[:5]:
    print("\nOrder ID:", order_id)
    print(
        duplicate_rows[
            duplicate_rows["order_id"] == order_id
        ][
            ["order_id", "source_system", "city",
             "created_at", "status", "gmv"]
        ].to_string(index=False)
    )

print("\n===== DUPLICATE INVESTIGATION COMPLETED =====")

# Step 7: Verify duplicate source combinations

print("\n===== SOURCE COMBINATION CHECK =====")

source_pairs = (
    duplicate_rows
    .sort_values(["order_id", "source_system"])
    .groupby("order_id")["source_system"]
    .agg(lambda x: " + ".join(x))
)

print("\nDuplicate source combinations:")
print(source_pairs.value_counts())

print("\n===== VERIFICATION COMPLETED =====")

# Step 8: Compare duplicate order records

print("\n===== DUPLICATE RECORD COMPARISON =====")

duplicate_comparison = duplicate_rows.copy()

# Compare important business columns
compare_columns = [
    "customer_id",
    "store_id",
    "rider_id",
    "city",
    "status",
    "gmv",
    "discount",
    "delivery_fee",
    "promo_code",
    "promised_minutes",
    "delivered_minutes"
]

comparison = (
    duplicate_comparison
    .groupby("order_id")[compare_columns]
    .nunique(dropna=False)
)

# Count duplicate groups with conflicting values
conflicts = comparison.gt(1).any(axis=1)

print("\nDuplicate groups with conflicting information:")
print(conflicts.sum())

print("\nDuplicate groups with identical business information:")
print((~conflicts).sum())

print("\nConflict examples:")

conflict_ids = comparison.index[conflicts][:5]

for order_id in conflict_ids:
    print("\nOrder ID:", order_id)

    print(
        duplicate_comparison[
            duplicate_comparison["order_id"] == order_id
        ][["order_id", "source_system"] + compare_columns]
        .to_string(index=False)
    )

print("\n===== COMPARISON COMPLETED =====")
# Remove duplicate order IDs after verifying business information
rows_before = len(orders)

orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
).copy()

rows_after = len(orders)

print("\n===== DEDUPLICATION RESULTS =====")
print("Rows before:", rows_before)
print("Rows after:", rows_after)
print("Duplicate rows removed:", rows_before - rows_after)
print("Remaining duplicate IDs:", orders["order_id"].duplicated().sum())
print("\n===== ORDER STATUS ANALYSIS =====")

print("\nOrder status counts:")
print(orders["status"].value_counts(dropna=False))

print("\nMissing delivered_minutes by status:")
print(
    orders.groupby("status")["delivered_minutes"]
    .agg(
        total_orders="count",
        missing_values=lambda x: x.isna().sum()
    )
)

print("\n===== GMV CHECK BY STATUS =====")
print(
    orders.groupby("status")["gmv"]
    .agg(["count", "sum", "mean"])
)
print("\n===== REFUND AND CANCELLATION INVESTIGATION =====")

print("\nSample refunded orders:")
print(
    orders[orders["status"] == "REFUNDED"][
        ["order_id", "customer_id", "created_at",
         "gmv", "discount", "delivery_fee", "status"]
    ].head(10).to_string(index=False)
)

print("\nSample cancelled orders:")
print(
    orders[orders["status"] == "CANCELLED"][
        ["order_id", "customer_id", "created_at",
         "gmv", "discount", "delivery_fee", "status"]
    ].head(10).to_string(index=False)
)

print("\nRefunded order ID examples:")
print(
    orders.loc[orders["status"] == "REFUNDED", "order_id"]
    .head(20).tolist()
)

print("\nCancelled order ID examples:")
print(
    orders.loc[orders["status"] == "CANCELLED", "order_id"]
    .head(20).tolist()
)
print("\n===== REFUND MATCHING CHECK =====")

refunds = orders[orders["status"] == "REFUNDED"].copy()

# Remove the -R suffix to identify the original order
refunds["original_order_id"] = (
    refunds["order_id"].astype(str).str.replace(r"-R$", "", regex=True)
)

# Keep only non-refund orders for matching
original_orders = orders[orders["status"] != "REFUNDED"].copy()

# Check whether each refund has a matching original order
original_ids = set(original_orders["order_id"].astype(str))

refunds["original_exists"] = refunds["original_order_id"].isin(original_ids)

print("Total refund records:", len(refunds))
print("Refunds with matching original:", refunds["original_exists"].sum())
print("Refunds without matching original:", (~refunds["original_exists"]).sum())

print("\nExamples of unmatched refunds:")
print(
    refunds.loc[
        ~refunds["original_exists"],
        ["order_id", "original_order_id", "customer_id", "gmv"]
    ].head(10).to_string(index=False)
)

print("\n===== REFUND CHECK COMPLETED =====")
print("\n===== NIGHT-ENABLED STORE ANALYSIS =====")

stores = pd.read_csv("data/raw/stores.csv")

print("\nStore counts by city and night status:")
print(
    stores.groupby(["city", "night_enabled"])
    .size()
    .unstack(fill_value=0)
)

print("\nTotal stores:", len(stores))
print(
    "Night-enabled stores:",
    stores["night_enabled"].sum()
)
print(
    "Non-night-enabled stores:",
    (~stores["night_enabled"]).sum()
)

print("\n===== STORE ANALYSIS COMPLETED =====")
print("\n===== NIGHT ORDER COVERAGE =====")

# Select completed orders during the night window
night_orders = orders[
    (orders["status"] == "DELIVERED") &
    (orders["created_ist"].dt.hour >= 0) &
    (orders["created_ist"].dt.hour < 4)
].copy()

# Extract calendar date in IST
night_orders["order_date"] = night_orders["created_ist"].dt.date

print("\nOverall date range:")
print("First date:", orders["created_ist"].min())
print("Last date:", orders["created_ist"].max())

print("\nNight orders:", len(night_orders))

print("\nNight orders by city:")
print(night_orders.groupby("city").size())

# Match stores to their night-enabled status
night_orders = night_orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

print("\nNight orders by store status:")
print(night_orders["night_enabled"].value_counts(dropna=False))

print("\nNight orders by store and date:")
print(
    night_orders.groupby(["store_id", "order_date"])
    .size()
    .describe()
)

print("\n===== NIGHT COVERAGE CHECK COMPLETED =====")
print("\n===== NIGHT STORE COST ALLOCATION =====")

# Get the complete calendar date range
start_date = orders["created_ist"].min().date()
end_date = orders["created_ist"].max().date()

dates = pd.date_range(start=start_date, end=end_date, freq="D")

# Create every night-enabled store and calendar date combination
night_stores = stores[stores["night_enabled"] == True].copy()

store_nights = pd.MultiIndex.from_product(
    [night_stores["store_id"], dates.date],
    names=["store_id", "order_date"]
).to_frame(index=False)

# Count delivered night orders per store and date
night_counts = (
    night_orders.groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_orders")
)

# Include nights with zero orders
store_nights = store_nights.merge(
    night_counts,
    on=["store_id", "order_date"],
    how="left"
)

store_nights["night_orders"] = (
    store_nights["night_orders"].fillna(0).astype(int)
)

# Fixed cost applies to every store-night
store_nights["fixed_cost"] = 2300.0

# Allocate fixed cost across orders where orders exist
store_nights["fixed_cost_per_order"] = (
    store_nights["fixed_cost"] /
    store_nights["night_orders"].replace(0, float("nan"))
)

print("Calendar nights:", len(dates))
print("Total store-nights:", len(store_nights))
print("Store-nights with orders:", (store_nights["night_orders"] > 0).sum())
print("Store-nights without orders:", (store_nights["night_orders"] == 0).sum())

print("\nTotal fixed night-store cost:")
print("₹", store_nights["fixed_cost"].sum())

print("\nFixed cost per order summary (active store-nights):")
print(store_nights["fixed_cost_per_order"].describe())

print("\n===== COST ALLOCATION COMPLETED =====")
print("\n===== CHECK ORDER COLUMNS =====")
print(orders.columns.tolist())

print("\n===== CHECK POSSIBLE TEST ORDERS =====")

for col in orders.columns:
    if "test" in col.lower():
        print("\nColumn:", col)
        print(orders[col].value_counts(dropna=False))
        # Remove test orders
orders = orders[orders["is_test"] == False].copy()

print("\n===== TEST ORDER REMOVAL =====")
print("Rows after removing test orders:", len(orders))
print("Test orders remaining:", orders["is_test"].sum())
print("\n===== SINCE LAUNCH ANALYSIS =====")

launch_date = pd.Timestamp("2026-09-28 00:00:00", tz="Asia/Kolkata")

since_launch = orders[
    orders["created_ist"] >= launch_date
].copy()

print("Total rows since launch:", len(since_launch))

print("\nOrder counts by status:")
print(since_launch["status"].value_counts())

print("\nDelivered orders since launch:")
print((since_launch["status"] == "DELIVERED").sum())

print("\nRefund rows since launch:")
print((since_launch["status"] == "REFUNDED").sum())
print("\n===== NIGHT AND DAY ANALYSIS =====")

# Keep delivered orders only
delivered = since_launch[
    since_launch["status"] == "DELIVERED"
].copy()

# Identify night orders (00:00 to before 04:00)
delivered["period"] = delivered["created_ist"].dt.hour.apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

print("\nDelivered orders by period:")
print(delivered["period"].value_counts())

print("\nOrder percentage by period:")
print(
    delivered["period"].value_counts(normalize=True).mul(100).round(2)
)
print("\n===== AVERAGE ORDER VALUE =====")

aov = delivered.groupby("period")["gmv"].agg(
    ["count", "mean", "sum"]
)

print(aov.round(2))
print("\n===== ON-TIME DELIVERY ANALYSIS =====")

delivered["is_on_time"] = (
    delivered["delivered_minutes"] <= delivered["promised_minutes"]
)

on_time = delivered.groupby("period")["is_on_time"].agg(
    total_orders="count",
    on_time_orders="sum",
    on_time_percentage="mean"
)

on_time["on_time_percentage"] = (
    on_time["on_time_percentage"] * 100
)

print(on_time.round(2))
print("\n===== RIDER COST DATA =====")

rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

print(rider_cost.to_string(index=False))
print("\n===== REFUND LINK VERIFICATION =====")

# Get refund records
refunds = orders[orders["status"] == "REFUNDED"].copy()

# Remove -R suffix to identify the original order
refunds["original_order_id"] = (
    refunds["order_id"].astype(str).str.replace(r"-R$", "", regex=True)
)

# Get original delivered orders
originals = orders[orders["status"] == "DELIVERED"].copy()

# Match refunds to original orders
refund_check = refunds.merge(
    originals[["order_id", "status", "gmv", "created_ist"]],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    indicator=True
)

print("Total refunds:", len(refunds))
print("Matched to delivered originals:",
      (refund_check["_merge"] == "both").sum())
print("Unmatched:",
      (refund_check["_merge"] == "left_only").sum())

print("\nRefunds by original order hour:")
refund_check["original_hour"] = (
    refund_check["created_ist_original"].dt.hour
)
print(refund_check["original_hour"].value_counts().sort_index())

print("\nRefund matching examples:")
print(
    refund_check[
        ["order_id_refund", "original_order_id",
         "gmv_refund", "gmv_original", "_merge"]
    ].head(10)
)
print("\n===== REFUND MATCHING SUMMARY =====")

print("Total refund records:", len(refund_check))

print(
    "Matched refunds:",
    (refund_check["_merge"] == "both").sum()
)

print(
    "Unmatched refunds:",
    (refund_check["_merge"] == "left_only").sum()
)

print("\nRefunds classified by original order period:")

refund_check["original_period"] = (
    refund_check["created_ist_original"].dt.hour.apply(
        lambda hour: "Night" if 0 <= hour < 4 else "Day"
    )
)

print(refund_check["original_period"].value_counts())

print("\nRefund GMV by original order period:")

print(
    refund_check.groupby("original_period")["gmv_refund"].agg(
        ["count", "sum"]
    ).round(2)
)
print("\n===== SINCE-LAUNCH REFUND ANALYSIS =====")

launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

# Keep refunds whose original delivered order was placed since launch
refunds_since_launch = refund_check[
    (refund_check["_merge"] == "both") &
    (refund_check["created_ist_original"] >= launch_date)
].copy()

# Classify using the original order's hour
refunds_since_launch["original_period"] = (
    refunds_since_launch["created_ist_original"].dt.hour.apply(
        lambda hour: "Night" if 0 <= hour < 4 else "Day"
    )
)

print("Refunds linked to orders since launch:",
      len(refunds_since_launch))

print("\nRefund GMV by original order period:")

print(
    refunds_since_launch.groupby("original_period")["gmv_refund"]
    .agg(["count", "sum"])
    .round(2)
)
print("\n===== CONTRIBUTION MARGIN CALCULATION =====")

# Hour of each delivered order
delivered["hour"] = delivered["created_ist"].dt.hour

# Load hourly rider costs
rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

# Attach rider cost to each order
delivered = delivered.merge(
    rider_cost,
    on="hour",
    how="left"
)

# Calculate net revenue
delivered["net_revenue"] = (
    0.22 * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

# Variable costs
delivered["packaging_cost"] = 7.0

delivered["contribution_before_store_cost"] = (
    delivered["net_revenue"]
    - delivered["rider_cost_per_order"]
    - delivered["packaging_cost"]
)

print("\nNight and day contribution before fixed store cost:")

print(
    delivered.groupby("period")[
        ["net_revenue", "rider_cost_per_order",
         "packaging_cost", "contribution_before_store_cost"]
    ].mean().round(2)
)
print("\n===== FINAL CONTRIBUTION MARGIN =====")

# 1. Total contribution before refunds, grouped by period
period_totals = delivered.groupby("period").agg(
    delivered_orders=("order_id", "count"),
    contribution_before_refunds=("contribution_before_store_cost", "sum")
)

# 2. Refund revenue adjustment
# Refund GMV is negative, so this reduces net revenue.
refund_adjustments = (
    refunds_since_launch.groupby("original_period")["gmv_refund"].sum()
    * 0.22
)

period_totals["refund_adjustment"] = (
    refund_adjustments.reindex(["Night", "Day"]).fillna(0)
)

# 3. Add refund adjustments
period_totals["contribution_after_refunds"] = (
    period_totals["contribution_before_refunds"]
    + period_totals["refund_adjustment"]
)

# 4. Calculate fixed night-store cost since launch
launch_date = pd.Timestamp(
    "2026-09-28 00:00:00",
    tz="Asia/Kolkata"
)

last_date = orders["created_ist"].max().date()

calendar_nights = len(
    pd.date_range(
        start=launch_date.date(),
        end=last_date,
        freq="D"
    )
)

night_store_count = int(
    stores["night_enabled"].sum()
)

fixed_night_store_cost = (
    calendar_nights * night_store_count * 2300
)

# 5. Subtract fixed cost from night contribution only
period_totals["fixed_store_cost"] = 0.0
period_totals.loc["Night", "fixed_store_cost"] = (
    fixed_night_store_cost
)

period_totals["final_contribution"] = (
    period_totals["contribution_after_refunds"]
    - period_totals["fixed_store_cost"]
)

# 6. Contribution margin per delivered order
period_totals["contribution_per_order"] = (
    period_totals["final_contribution"]
    / period_totals["delivered_orders"]
)

print("Calendar nights since launch:", calendar_nights)
print("Night-enabled stores:", night_store_count)
print("Total fixed night-store cost: ₹",
      fixed_night_store_cost)

print("\nFinal contribution results:")
print(period_totals.round(2))
print("\n===== CITY-WISE NIGHT CONTRIBUTION =====")

# Night delivered orders
night_delivered = delivered[
    delivered["period"] == "Night"
].copy()

# Contribution before refunds
city_contribution = night_delivered.groupby("city").agg(
    night_orders=("order_id", "count"),
    contribution_before_refunds=(
        "contribution_before_store_cost", "sum"
    )
)

# Create original order ID to city mapping
order_city_map = (
    originals.set_index("order_id")["city"].to_dict()
)

# Map city directly without merging
refunds_since_launch["city"] = (
    refunds_since_launch["original_order_id"].map(order_city_map)
)

# Keep night refunds
refund_city = refunds_since_launch[
    refunds_since_launch["original_period"] == "Night"
].copy()

# Refund adjustment by city
refund_by_city = (
    refund_city.groupby("city")["gmv_refund"].sum() * 0.22
)

city_contribution["refund_adjustment"] = (
    refund_by_city.reindex(city_contribution.index).fillna(0)
)

# Fixed store cost per city
fixed_cost_per_city = 4 * 57 * 2300

city_contribution["fixed_store_cost"] = fixed_cost_per_city

city_contribution["final_contribution"] = (
    city_contribution["contribution_before_refunds"]
    + city_contribution["refund_adjustment"]
    - city_contribution["fixed_store_cost"]
)

city_contribution["contribution_per_order"] = (
    city_contribution["final_contribution"]
    / city_contribution["night_orders"]
)

print(
    city_contribution.sort_values(
        "contribution_per_order"
    ).round(2)
)
print("\n===== NIGHT CUSTOMER REPEAT RATE =====")

# Count night orders per customer
night_customer_orders = (
    night_delivered.groupby("customer_id")["order_id"]
    .count()
)

# Customers with at least one night order
total_night_customers = len(night_customer_orders)

# Customers with two or more night orders
repeat_night_customers = (
    night_customer_orders >= 2
).sum()

# Repeat rate
night_repeat_rate = (
    repeat_night_customers / total_night_customers
) * 100

print("Customers with at least one night order:",
      total_night_customers)

print("Customers with 2 or more night orders:",
      repeat_night_customers)

print("Night repeat rate:",
      round(night_repeat_rate, 2), "%")
print("\n===== NIGHT AND DAY REFUND RATE =====")

# Original delivered GMV by period
gmv_by_period = delivered.groupby("period")["gmv"].sum()

# Refund GMV by original order period
refund_gmv_by_period = (
    refunds_since_launch.groupby("original_period")["gmv_refund"].sum()
)

# Refund rate as a positive percentage
refund_rate = (
    refund_gmv_by_period.abs()
    / gmv_by_period
    * 100
)

refund_results = pd.DataFrame({
    "original_gmv": gmv_by_period,
    "refunded_gmv": refund_gmv_by_period.abs(),
    "refund_rate_percentage": refund_rate
})

print(refund_results.round(2))
print("\n===== FINAL DATA QUALITY METRICS =====")

raw_orders = pd.read_csv("data/raw/orders.csv")

print("Raw order rows:", len(raw_orders))

print(
    "Duplicate rows removed:",
    raw_orders.duplicated(subset=["order_id"]).sum()
)

print(
    "Raw UTC timestamp rows:",
    raw_orders["created_at"].astype(str).str.endswith("Z").sum()
)
print("\n===== EXPERIMENT ASSIGNMENT CHECK =====")

experiment = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

print("\nGroup counts:")
print(experiment["experiment_group"].value_counts())

print("\nUnique customers:")
print(experiment["customer_id"].nunique())

print("\nDuplicate customer assignments:")
print(experiment["customer_id"].duplicated().sum())

print("\nAssignment dates:")
print(experiment["assigned_at"].value_counts())
print("\n===== FREE DELIVERY EXPERIMENT =====")

# Count night orders for each customer
night_orders_per_customer = (
    night_delivered.groupby("customer_id")
    .size()
    .reset_index(name="night_orders")
)

# Include every assigned user, including those with zero orders
experiment_results = experiment.merge(
    night_orders_per_customer,
    on="customer_id",
    how="left"
)

experiment_results["night_orders"] = (
    experiment_results["night_orders"].fillna(0)
)

# Calculate metrics for each experiment group
experiment_summary = experiment_results.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "count"),
    total_night_orders=("night_orders", "sum"),
    orders_per_assigned_user=("night_orders", "mean")
)

# Calculate percentage lift
free_delivery_rate = experiment_summary.loc[
    "free_delivery", "orders_per_assigned_user"
]

control_rate = experiment_summary.loc[
    "control", "orders_per_assigned_user"
]

lift = (
    (free_delivery_rate - control_rate)
    / control_rate
) * 100

print("\nExperiment summary:")
print(experiment_summary.round(4))

print("\nFree-delivery group orders per user:",
      round(free_delivery_rate, 4))

print("Control group orders per user:",
      round(control_rate, 4))

print("Percentage lift:",
      round(lift, 2), "%")

print("\n===== EXPERIMENT STATISTICAL ANALYSIS =====")

import numpy as np
from scipy.stats import ttest_ind

# Step 1: Separate customer-level order counts
free_users = experiment_results.loc[
    experiment_results["experiment_group"] == "free_delivery",
    "night_orders"
].to_numpy()

control_users = experiment_results.loc[
    experiment_results["experiment_group"] == "control",
    "night_orders"
].to_numpy()

# Step 2: Calculate group averages
free_mean = free_users.mean()
control_mean = control_users.mean()

# Step 3: Calculate observed percentage lift
observed_lift = (
    (free_mean - control_mean) / control_mean
) * 100

# Step 4: Perform Welch's independent two-sample t-test
test_result = ttest_ind(
    free_users,
    control_users,
    equal_var=False
)

p_value = test_result.pvalue

print("\n--- EXPERIMENT RESULTS ---")
print("Free-delivery assigned users:", len(free_users))
print("Control assigned users:", len(control_users))

print("Free-delivery average orders per user:",
      round(free_mean, 4))

print("Control average orders per user:",
      round(control_mean, 4))

print("Observed percentage lift:",
      round(observed_lift, 2), "%")

print("Welch t-test p-value:",
      f"{p_value:.3e}")


# Step 5: Customer-level bootstrap confidence interval
rng = np.random.default_rng(42)

bootstrap_lifts = []

iterations = 10000

for i in range(iterations):

    free_sample = rng.choice(
        free_users,
        size=len(free_users),
        replace=True
    )

    control_sample = rng.choice(
        control_users,
        size=len(control_users),
        replace=True
    )

    free_sample_mean = free_sample.mean()
    control_sample_mean = control_sample.mean()

    if control_sample_mean > 0:

        sample_lift = (
            (free_sample_mean - control_sample_mean)
            / control_sample_mean
        ) * 100

        bootstrap_lifts.append(sample_lift)


# Step 6: Calculate 95% confidence interval
lower_ci, upper_ci = np.percentile(
    bootstrap_lifts,
    [2.5, 97.5]
)

print("\n--- 95% BOOTSTRAP CONFIDENCE INTERVAL ---")

print("Lower confidence limit:",
      round(lower_ci, 2), "%")

print("Upper confidence limit:",
      round(upper_ci, 2), "%")


# Step 7: Statistical significance conclusion
print("\n--- FINAL STATISTICAL CONCLUSION ---")

if p_value < 0.05:
    print("Result: Statistically significant.")
else:
    print("Result: Not statistically significant.")

if lower_ci > 0:
    print("Confidence interval indicates a positive lift.")
elif upper_ci < 0:
    print("Confidence interval indicates a negative lift.")
else:
    print("Confidence interval includes zero.")

print("\n===== STATISTICAL ANALYSIS COMPLETED =====")

import duckdb

con = duckdb.connect()

query = """
WITH delivered_orders AS (
    SELECT order_id, city, gmv
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'DELIVERED'
      AND created_ist >= '2026-09-28 00:00:00+05:30'
),
refunds AS (
    SELECT
        REGEXP_REPLACE(order_id, '-R$', '') AS original_order_id,
        gmv AS refund_gmv
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'REFUNDED'
)
SELECT
    d.city,
    ROUND(SUM(d.gmv), 2) AS delivered_gmv,
    ROUND(ABS(SUM(COALESCE(r.refund_gmv, 0))), 2) AS refunded_gmv,
    ROUND(SUM(d.gmv) + SUM(COALESCE(r.refund_gmv, 0)), 2) AS net_gmv
FROM delivered_orders d
LEFT JOIN refunds r
    ON d.order_id = r.original_order_id
GROUP BY d.city
ORDER BY net_gmv DESC;
"""

result = con.execute(query).fetchdf()

print("\n===== QUESTION 2: NET GMV BY CITY =====")
print(result)

print("\n===== SAVING CLEANED DATA =====")

import os

# Create processed folder if it doesn't exist
os.makedirs("data/processed", exist_ok=True)

# Save cleaned orders
orders.to_csv(
    "data/processed/orders_cleaned.csv",
    index=False
)

# Save delivered orders since launch
delivered.to_csv(
    "data/processed/delivered_since_launch.csv",
    index=False
)

# Save experiment results
experiment_results.to_csv(
    "data/processed/experiment_results.csv",
    index=False
)

print("Cleaned orders saved successfully.")
print("Delivered orders saved successfully.")
print("Experiment results saved successfully.")

print("\n===== DATA EXPORT COMPLETED =====")
print("\n===== TESTING SQL QUERY =====")


import duckdb

con = duckdb.connect()

query = """
WITH delivered_orders AS (
    SELECT
        order_id,
        city,
        gmv
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'DELIVERED'
      AND created_ist >= '2026-09-28 00:00:00+05:30'
),

refunds AS (
    SELECT
        REGEXP_REPLACE(order_id, '-R$', '') AS original_order_id,
        gmv AS refund_gmv
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
    WHERE status = 'REFUNDED'
),

city_gmv AS (
    SELECT
        d.city,
        SUM(d.gmv) AS delivered_gmv,
        SUM(COALESCE(r.refund_gmv, 0)) AS refund_gmv
    FROM delivered_orders d
    LEFT JOIN refunds r
        ON d.order_id = r.original_order_id
    GROUP BY d.city
)

SELECT
    city,
    ROUND(delivered_gmv, 2) AS delivered_gmv,
    ROUND(ABS(refund_gmv), 2) AS refunded_gmv,
    ROUND(delivered_gmv + refund_gmv, 2) AS net_gmv
FROM city_gmv
ORDER BY net_gmv DESC;
"""

result = con.execute(query).fetchdf()

print("\n===== QUESTION 2: NET GMV BY CITY =====")
print(result)
print("\n===== QUESTION 3: NIGHT ORDER SHARE =====")

query = """
SELECT
    COUNT(*) AS total_delivered_orders,
    SUM(
        CASE
            WHEN EXTRACT(HOUR FROM created_ist) < 4
            THEN 1 ELSE 0
        END
    ) AS night_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN EXTRACT(HOUR FROM created_ist) < 4
                THEN 1 ELSE 0
            END
        ) / COUNT(*), 2
    ) AS night_order_percentage
FROM read_csv_auto('data/processed/orders_cleaned.csv')
WHERE status = 'DELIVERED'
  AND created_ist >= '2026-09-28 00:00:00+05:30';
"""

result = con.execute(query).fetchdf()
print(result)
print("\n===== QUESTION 4: AVERAGE ORDER VALUE =====")

query = """
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_ist) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS total_orders,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM read_csv_auto('data/processed/orders_cleaned.csv')
WHERE status = 'DELIVERED'
  AND created_ist >= '2026-09-28 00:00:00+05:30'
GROUP BY period
ORDER BY period;
"""

result = con.execute(query).fetchdf()
print(result)
print("\n===== QUESTION 5: ON-TIME DELIVERY =====")

query = """
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_ist) < 4
        THEN 'Night'
        ELSE 'Day'
    END AS period,
    COUNT(*) AS total_orders,
    SUM(
        CASE
            WHEN delivered_minutes <= promised_minutes
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes
                THEN 1 ELSE 0
            END
        ) / COUNT(*), 2
    ) AS on_time_percentage
FROM read_csv_auto('data/processed/orders_cleaned.csv')
WHERE status = 'DELIVERED'
  AND created_ist >= '2026-09-28 00:00:00+05:30'
GROUP BY period;
"""

result = con.execute(query).fetchdf()
print(result)
print("\n===== CHECK PROCESSED DATA COLUMNS =====")

result = con.execute("""
    DESCRIBE
    SELECT *
    FROM read_csv_auto('data/processed/orders_cleaned.csv')
""").fetchdf()

print(result[["column_name", "column_type"]])
print("\n===== QUESTION 6: CONTRIBUTION MARGIN =====")

with open("sql/business_questions.sql", "r", encoding="utf-8") as file:
    sql_queries = file.read()

q6_query = sql_queries.split("-- QUESTION 6: CONTRIBUTION MARGIN PER ORDER")[1]

result = con.execute(
    "-- QUESTION 6: CONTRIBUTION MARGIN PER ORDER" + q6_query
).fetchdf()

print(result)
print("\n===== QUESTION 7: CITY NIGHT CONTRIBUTION =====")

with open("sql/business_questions.sql", "r", encoding="utf-8") as file:
    sql_queries = file.read()

q7_query = sql_queries.split(
    "-- QUESTION 7: CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION"
)[1]

result = con.execute(
    "-- QUESTION 7: CITY WITH MOST NEGATIVE NIGHT CONTRIBUTION" + q7_query
).fetchdf()

print(result)
print("\n===== QUESTION 8: NIGHT REPEAT RATE =====")

with open("sql/business_questions.sql", "r", encoding="utf-8") as file:
    sql_queries = file.read()

q8_query = sql_queries.split(
    "-- QUESTION 8: NIGHT REPEAT RATE"
)[1]

result = con.execute(
    "-- QUESTION 8: NIGHT REPEAT RATE" + q8_query
).fetchdf()

print(result)
print("\n===== QUESTION 9: REFUND RATE =====")

with open("sql/business_questions.sql", "r", encoding="utf-8") as file:
    sql_queries = file.read()

q9_query = sql_queries.split(
    "-- QUESTION 9: REFUND RATE NIGHT VS DAY"
)[1]

result = con.execute(
    "-- QUESTION 9: REFUND RATE NIGHT VS DAY" + q9_query
).fetchdf()

print(result)
print("\n===== QUESTION 10: DUPLICATE ROWS REMOVED =====")

with open("sql/business_questions.sql", "r", encoding="utf-8") as file:
    sql_queries = file.read()

q10_query = sql_queries.split(
    "-- QUESTION 10: DUPLICATE ORDER ROWS REMOVED"
)[1]

result = con.execute(
    "-- QUESTION 10: DUPLICATE ORDER ROWS REMOVED" + q10_query
).fetchdf()

print(result)
print("\n===== QUESTION 11: UTC TIMESTAMP ROWS =====")

with open("sql/business_questions.sql", "r", encoding="utf-8") as file:
    sql_queries = file.read()

q11_query = sql_queries.split(
    "-- QUESTION 11: RAW ROWS WITH UTC TIMESTAMPS"
)[1]

result = con.execute(
    "-- QUESTION 11: RAW ROWS WITH UTC TIMESTAMPS" + q11_query
).fetchdf()

print(result)
print("\n===== CHECK EXPERIMENT CSV COLUMNS =====")

experiment_columns = con.execute("""
    DESCRIBE
    SELECT *
    FROM read_csv_auto('data/raw/experiment_assignment.csv')
""").fetchdf()

print(experiment_columns[["column_name", "column_type"]])
print("\n===== QUESTION 12: EXPERIMENT ANALYSIS =====")

with open("sql/business_questions.sql", "r", encoding="utf-8") as file:
    sql_queries = file.read()

q12_query = sql_queries.split(
    "-- QUESTION 12: EXPERIMENT ANALYSIS"
)[1]

result = con.execute(
    "-- QUESTION 12: EXPERIMENT ANALYSIS" + q12_query
).fetchdf()

print(result)