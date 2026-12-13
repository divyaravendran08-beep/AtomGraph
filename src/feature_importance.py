
import joblib
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

# Load trained model
model = joblib.load("models/atmo_model.pkl")

# Get preprocessing and Random Forest classifier
preprocessor = model.named_steps["preprocessing"]
classifier = model.named_steps["classifier"]

# Get transformed feature names
feature_names = preprocessor.get_feature_names_out()

# Get feature importance scores
importance = classifier.feature_importances_

# Create DataFrame
importance_df = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance
})

# Sort and select top 15
importance_df = importance_df.sort_values(
    by="Importance", ascending=False
).head(15)

# Save results
Path("results").mkdir(exist_ok=True)
importance_df.to_csv(
    "results/feature_importance.csv", index=False
)

# Plot graph
plt.figure(figsize=(12, 7))
plt.barh(
    importance_df["Feature"][::-1],
    importance_df["Importance"][::-1]
)

plt.xlabel("Importance Score")
plt.ylabel("Supply Chain Features")
plt.title("AtmoGraph - Top 15 Delivery Risk Factors")
plt.tight_layout()

plt.savefig("results/feature_importance.png", dpi=300)
plt.show()

print("Feature importance analysis completed!")
print(importance_df.to_string(index=False))
