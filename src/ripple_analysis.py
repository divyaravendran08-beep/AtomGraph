
import pandas as pd
import matplotlib.pyplot as plt
import os

# Load dataset
df = pd.read_csv(
    "Data/Raw/DataCoSupplyChainDataset.csv",
    encoding="latin1"
)

os.makedirs("results", exist_ok=True)

print("AtmoGraph - Ripple Effect Analysis Started")

# Calculate delivery delay
df["Delay_Days"] = (
    df["Days for shipping (real)"] -
    df["Days for shipment (scheduled)"]
)

# 1. Regional risk analysis
region = df.groupby("Order Region").agg(
    Total_Records=("Late_delivery_risk", "count"),
    Risk_Rate=("Late_delivery_risk", "mean"),
    Average_Delay=("Delay_Days", "mean")
).reset_index()

region["Risk_Percentage"] = region["Risk_Rate"] * 100

region = region.sort_values(
    "Risk_Percentage", ascending=False
)

print("\nRegional Risk Analysis:")
print(region.head(10))

# 2. Shipping mode analysis
shipping = df.groupby("Shipping Mode").agg(
    Total_Records=("Late_delivery_risk", "count"),
    Risk_Rate=("Late_delivery_risk", "mean"),
    Average_Delay=("Delay_Days", "mean")
).reset_index()

shipping["Risk_Percentage"] = shipping["Risk_Rate"] * 100

print("\nShipping Mode Analysis:")
print(shipping)

# 3. Product category analysis
category = df.groupby("Category Name").agg(
    Total_Records=("Late_delivery_risk", "count"),
    Risk_Rate=("Late_delivery_risk", "mean")
).reset_index()

category["Risk_Percentage"] = category["Risk_Rate"] * 100

category = category.sort_values(
    "Risk_Percentage", ascending=False
)

print("\nTop 10 Risky Product Categories:")
print(category.head(10))

# Save analysis results
region.to_csv("results/regional_risk.csv", index=False)
shipping.to_csv("results/shipping_risk.csv", index=False)
category.to_csv("results/category_risk.csv", index=False)

# 4. Regional risk graph
plt.figure(figsize=(10, 6))

plt.barh(
    region["Order Region"].head(10),
    region["Risk_Percentage"].head(10)
)

plt.title("Top 10 Regions - Late Delivery Risk")
plt.xlabel("Risk Percentage")
plt.ylabel("Region")
plt.tight_layout()

plt.savefig("results/regional_risk.png")
plt.show()

# 5. Shipping risk graph
plt.figure(figsize=(8, 5))

plt.bar(
    shipping["Shipping Mode"],
    shipping["Risk_Percentage"]
)

plt.title("Late Delivery Risk by Shipping Mode")
plt.xlabel("Shipping Mode")
plt.ylabel("Risk Percentage")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig("results/shipping_risk.png")
plt.show()

print("\nAtmoGraph Ripple Analysis Completed!")
