
import pandas as pd

# Load dataset
df = pd.read_csv(
    "Data/Raw/DataCoSupplyChainDataset.csv",
    encoding="latin1"
)

# Dataset overview
print("Dataset Shape:", df.shape)

# Missing values
print("\nMissing Values:")
print(df.isnull().sum().sort_values(ascending=False).head(15))

# Duplicate records
print("\nDuplicate Records:", df.duplicated().sum())

# Late delivery risk distribution
print("\nLate Delivery Risk:")
print(df["Late_delivery_risk"].value_counts())

# Statistical summary
print("\nStatistical Summary:")
print(df.describe())

print("\nEDA Completed Successfully!")

import matplotlib.pyplot as plt

# Analyze late delivery risk
risk = df["Late_delivery_risk"].value_counts().sort_index()

plt.figure(figsize=(7, 5))
risk.plot(kind="bar")

plt.title("Late Delivery Risk Distribution")
plt.xlabel("Late Delivery Risk")
plt.ylabel("Number of Orders")
plt.xticks([0, 1], ["No Risk", "Risk"], rotation=0)

plt.tight_layout()
plt.savefig("results/late_delivery_risk.png")

print("Graph generated successfully!")
plt.show()