
import streamlit as st
import pandas as pd
import joblib
import matplotlib.pyplot as plt
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="AtmoGraph",
    page_icon="🌐",
    layout="wide"
)

st.title("🌐 AtmoGraph")
st.write("Supply Chain Ripple Effect Predictor")

# Load dataset and model
@st.cache_data
def load_data():
    return pd.read_csv(
        "Data/Raw/DataCoSupplyChainDataset.csv",
        encoding="latin1"
    )

@st.cache_resource
def load_model():
    return joblib.load("models/atmo_model.pkl")

df = load_data()
model = load_model()

# Regional Risk Analysis
st.header("🌍 Regional Risk Analysis")

region = (
    df.groupby("Order Region")["Late_delivery_risk"]
    .mean().mul(100)
    .sort_values(ascending=False)
)

st.bar_chart(region.head(10))
st.caption("Top 10 regions with the highest late-delivery risk.")

# Risk Distribution
st.header("📊 Delivery Risk Distribution")

distribution = (
    df["Late_delivery_risk"]
    .value_counts()
    .reindex([0, 1], fill_value=0)
)

distribution.index = ["No Risk", "Risk"]
st.bar_chart(distribution)

st.divider()

# Feature Importance
st.header("🔍 Explainable AI - Feature Importance")
st.write("Understand which factors influence delivery-risk predictions.")

importance_path = Path("results/feature_importance.csv")

if importance_path.exists():
    importance_df = pd.read_csv(importance_path)
    st.bar_chart(
        importance_df.set_index("Feature")["Importance"]
    )
    st.caption("Top 15 model features ranked by importance.")
else:
    st.warning("Run src/feature_importance.py to generate feature importance.")

st.divider()

# Prediction
st.header("🤖 Predict Delivery Risk")
st.write("Enter order details to predict late-delivery risk.")

features = [
    "Type", "Days for shipment (scheduled)", "Benefit per order",
    "Sales per customer", "Category Id", "Customer City",
    "Customer Country", "Customer Segment", "Department Name",
    "Market", "Order Region", "Order State", "Product Category Id",
    "Product Price", "Order Item Discount", "Order Item Discount Rate",
    "Order Item Quantity", "Order Item Total", "Order Profit Per Order",
    "Shipping Mode"
]

categorical = [
    "Type", "Customer City", "Customer Country",
    "Customer Segment", "Department Name", "Market",
    "Order Region", "Order State", "Shipping Mode"
]

numeric = [
    "Days for shipment (scheduled)", "Benefit per order",
    "Sales per customer", "Category Id", "Product Category Id",
    "Product Price", "Order Item Discount",
    "Order Item Discount Rate", "Order Item Quantity",
    "Order Item Total", "Order Profit Per Order"
]

with st.form("prediction_form"):
    st.subheader("Order Information")
    input_data = {}
    col1, col2 = st.columns(2)

    with col1:
        for feature in categorical[:4]:
            options = sorted(df[feature].dropna().unique().tolist())
            input_data[feature] = st.selectbox(feature, options)

        for feature in numeric[:6]:
            input_data[feature] = st.number_input(
                feature, value=float(df[feature].median())
            )

    with col2:
        for feature in categorical[4:]:
            options = sorted(df[feature].dropna().unique().tolist())
            input_data[feature] = st.selectbox(feature, options)

        for feature in numeric[6:]:
            input_data[feature] = st.number_input(
                feature, value=float(df[feature].median())
            )

    predict = st.form_submit_button("🔮 Predict Delivery Risk")

if predict:
    input_df = pd.DataFrame([input_data], columns=features)
    prediction = model.predict(input_df)[0]

    if prediction == 1:
        st.error("⚠️ Late Delivery Risk Detected!")
    else:
        st.success("✅ No Late Delivery Risk Detected!")

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(input_df)[0]
        risk_index = list(model.classes_).index(1)

        st.metric(
            "Predicted Late Delivery Risk",
            f"{probabilities[risk_index] * 100:.2f}%"
        )

st.divider()
st.markdown(
    "<center>AtmoGraph | Supply Chain Analytics Project</center>",
    unsafe_allow_html=True
)
