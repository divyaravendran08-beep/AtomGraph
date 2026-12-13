
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
DATA_PATH = Path("Data/Raw/DataCoSupplyChainDataset.csv")
RESULTS_PATH = Path("results")
RESULTS_PATH.mkdir(exist_ok=True)

print("=" * 55)
print("       ATMOGRAPH - ADVANCED RIPPLE ANALYSIS")
print("=" * 55)

# Load dataset
df = pd.read_csv(DATA_PATH, encoding="latin1")

# Calculate delivery delay
df["Delay_Days"] = (
    df["Days for shipping (real)"]
    - df["Days for shipment (scheduled)"]
)

# ------------------------------------------------
# 1. REGIONAL RISK ANALYSIS
# ------------------------------------------------

region = df.groupby("Order Region").agg(
    Total_Shipments=("Late_delivery_risk", "count"),
    Risk_Rate=("Late_delivery_risk", "mean"),
    Average_Delay=("Delay_Days", "mean")
).reset_index()

region["Risk_Percentage"] = region["Risk_Rate"] * 100

region = region.sort_values(
    "Risk_Percentage", ascending=False
)

region.to_csv(RESULTS_PATH / "regional_risk.csv", index=False)

# ------------------------------------------------
# 2. SHIPPING MODE PERFORMANCE
# ------------------------------------------------

shipping = df.groupby("Shipping Mode").agg(
    Total_Shipments=("Late_delivery_risk", "count"),
    Risk_Rate=("Late_delivery_risk", "mean"),
    Average_Delay=("Delay_Days", "mean")
).reset_index()

shipping["Risk_Percentage"] = shipping["Risk_Rate"] * 100

shipping = shipping.sort_values(
    "Risk_Percentage", ascending=False
)

shipping.to_csv(RESULTS_PATH / "shipping_risk.csv", index=False)

# ------------------------------------------------
# 3. PRODUCT CATEGORY RISK
# ------------------------------------------------

category = df.groupby("Category Name").agg(
    Total_Shipments=("Late_delivery_risk", "count"),
    Risk_Rate=("Late_delivery_risk", "mean"),
    Average_Delay=("Delay_Days", "mean")
).reset_index()

category["Risk_Percentage"] = category["Risk_Rate"] * 100

category = category.sort_values(
    "Risk_Percentage", ascending=False
)

category.to_csv(RESULTS_PATH / "category_risk.csv", index=False)

# ------------------------------------------------
# 4. REGIONAL + CATEGORY RIPPLE ANALYSIS
# ------------------------------------------------

ripple = df.groupby(
    ["Order Region", "Category Name"]
).agg(
    Total_Shipments=("Late_delivery_risk", "count"),
    Risk_Rate=("Late_delivery_risk", "mean"),
    Average_Delay=("Delay_Days", "mean")
).reset_index()

ripple["Risk_Percentage"] = ripple["Risk_Rate"] * 100

# Ignore combinations with very few shipments
ripple = ripple[ripple["Total_Shipments"] >= 30]

ripple = ripple.sort_values(
    "Risk_Percentage", ascending=False
)

ripple.to_csv(
    RESULTS_PATH / "regional_category_ripple.csv",
    index=False
)

# ------------------------------------------------
# 5. DELAY SEVERITY ANALYSIS
# ------------------------------------------------

df["Delay_Severity"] = pd.cut(
    df["Delay_Days"],
    bins=[float("-inf"), 0, 2, 5, float("inf")],
    labels=[
        "On Time or Early",
        "Minor Delay",
        "Moderate Delay",
        "Severe Delay"
    ]
)

severity = (
    df["Delay_Severity"]
    .value_counts()
    .reindex(
        [
            "On Time or Early",
            "Minor Delay",
            "Moderate Delay",
            "Severe Delay"
        ],
        fill_value=0
    )
    .reset_index()
)

severity.columns = ["Delay Severity", "Shipment Count"]

severity.to_csv(
    RESULTS_PATH / "delay_severity.csv",
    index=False
)

# ------------------------------------------------
# 6. GENERATE BUSINESS INSIGHTS
# ------------------------------------------------

highest_region = region.iloc[0]
highest_category = category.iloc[0]
highest_shipping = shipping.iloc[0]

insights = [
    "ATMOGRAPH - SUPPLY CHAIN RIPPLE INSIGHTS",
    "=" * 45,
    "",
    f"Total shipments analyzed: {len(df):,}",
    f"Overall late delivery risk: {df['Late_delivery_risk'].mean() * 100:.2f}%",
    f"Average delivery delay: {df['Delay_Days'].mean():.2f} days",
    "",
    "HIGHEST RISK REGION",
    f"{highest_region['Order Region']}: {highest_region['Risk_Percentage']:.2f}%",
    "",
    "HIGHEST RISK PRODUCT CATEGORY",
    f"{highest_category['Category Name']}: {highest_category['Risk_Percentage']:.2f}%",
    "",
    "HIGHEST RISK SHIPPING MODE",
    f"{highest_shipping['Shipping Mode']}: {highest_shipping['Risk_Percentage']:.2f}%",
    "",
    "TOP REGIONAL-CATEGORY RISK COMBINATIONS",
]

for _, row in ripple.head(5).iterrows():
    insights.append(
        f"{row['Order Region']} - {row['Category Name']}: "
        f"{row['Risk_Percentage']:.2f}% risk "
        f"({row['Total_Shipments']} shipments)"
    )

insights.extend([
    "",
    "RECOMMENDATIONS",
    "- Review operations in the highest-risk regions.",
    "- Investigate high-risk product categories.",
    "- Evaluate shipping modes with higher delay risk.",
    "- Monitor regional and category combinations.",
    "- Prioritize shipments with severe delivery delays."
])

with open(
    RESULTS_PATH / "ripple_insights.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write("\n".join(insights))

# ------------------------------------------------
# 7. VISUALIZATIONS
# ------------------------------------------------

# Regional risk
plt.figure(figsize=(11, 7))
top_regions = region.head(10).sort_values("Risk_Percentage")

plt.barh(
    top_regions["Order Region"],
    top_regions["Risk_Percentage"]
)

plt.xlabel("Late Delivery Risk (%)")
plt.title("AtmoGraph - Highest Risk Regions")
plt.tight_layout()
plt.savefig(RESULTS_PATH / "regional_risk.png", dpi=300)
plt.close()

# Shipping mode comparison
plt.figure(figsize=(9, 5))

plt.bar(
    shipping["Shipping Mode"],
    shipping["Risk_Percentage"]
)

plt.ylabel("Late Delivery Risk (%)")
plt.title("Delivery Risk by Shipping Mode")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig(RESULTS_PATH / "shipping_risk.png", dpi=300)
plt.close()

# Product category risk
plt.figure(figsize=(11, 7))
top_categories = category.head(10).sort_values("Risk_Percentage")

plt.barh(
    top_categories["Category Name"],
    top_categories["Risk_Percentage"]
)

plt.xlabel("Late Delivery Risk (%)")
plt.title("Highest Risk Product Categories")
plt.tight_layout()
plt.savefig(RESULTS_PATH / "category_risk.png", dpi=300)
plt.close()

# Delay severity
plt.figure(figsize=(9, 5))

plt.bar(
    severity["Delay Severity"].astype(str),
    severity["Shipment Count"]
)

plt.ylabel("Number of Shipments")
plt.title("Supply Chain Delay Severity")
plt.xticks(rotation=15)
plt.tight_layout()
plt.savefig(RESULTS_PATH / "delay_severity.png", dpi=300)
plt.close()

print("\nADVANCED RIPPLE ANALYSIS COMPLETED!")
print("\nTop 5 Risk Regions:")
print(region[["Order Region", "Risk_Percentage"]].head())

print("\nTop 5 Risk Categories:")
print(category[["Category Name", "Risk_Percentage"]].head())

print("\nTop 5 Regional-Category Combinations:")
print(ripple.head(5))

print("\nReports saved in the results folder.")
