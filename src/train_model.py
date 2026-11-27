from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

# Load dataset
df = pd.read_csv(
    "Data/Raw/DataCoSupplyChainDataset.csv",
    encoding="latin1"
)

# Select features available before delivery
features = [
    "Type",
    "Days for shipment (scheduled)",
    "Benefit per order",
    "Sales per customer",
    "Category Id",
    "Customer City",
    "Customer Country",
    "Customer Segment",
    "Department Name",
    "Market",
    "Order Region",
    "Order State",
    "Product Category Id",
    "Product Price",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Order Item Quantity",
    "Order Item Total",
    "Order Profit Per Order",
    "Shipping Mode"
]

target = "Late_delivery_risk"

# Keep available columns
features = [col for col in features if col in df.columns]

X = df[features]
y = df[target]

# Identify column types
numeric = X.select_dtypes(include="number").columns
categorical = X.select_dtypes(exclude="number").columns

# Preprocessing
preprocessor = ColumnTransformer([
    ("num", SimpleImputer(strategy="median"), numeric),
    ("cat", Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ]), categorical)
])

# Random Forest model
model = Pipeline([
    ("preprocessing", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    ))
])

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Train model
print("Training AtmoGraph model...")
model.fit(X_train, y_train)

# Predictions
predictions = model.predict(X_test)

# Evaluation
print("\nAccuracy:", accuracy_score(y_test, predictions))
print("\nClassification Report:")
print(classification_report(y_test, predictions))

# Save model
joblib.dump(model, "models/atmo_model.pkl")

print("\nModel saved successfully!")

# Confusion Matrix
cm = confusion_matrix(y_test, predictions)

display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=["No Risk", "Risk"]
)

display.plot(cmap="Blues")
plt.title("AtmoGraph - Confusion Matrix")
plt.tight_layout()

plt.savefig("results/confusion_matrix.png")
plt.show()

print("Confusion matrix saved successfully!")
