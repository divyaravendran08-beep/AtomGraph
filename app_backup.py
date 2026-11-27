import streamlit as st
import pandas as pd
import joblib

st.set_page_config(page_title="AtmoGraph", layout="wide")

st.title("🌐 AtmoGraph")
st.subheader("Supply Chain Ripple Effect Predictor")

# Load dataset and model
df = pd.read_csv(
    "Data/Raw/DataCoSupplyChainDataset.csv",
    encoding="latin1"
)

model = joblib.load("models/atmo_model.pkl")

# Dashboard metrics
c1, c2, c3 = st.columns(3)

c1.metric("Total Orders", f"{len(df):,}")
c2.metric(
    "Late Delivery Risk",
    f"{df['Late_delivery_risk'].mean() * 100:.2f}%"
)
c3.metric(
    "No Risk",
    f"{(1 - df['Late_delivery_risk'].mean()) * 100:.2f}%"
)

st.divider()

st.header("📊 Regional Risk Analysis")
region = df.groupby("Order Region")["Late_delivery_risk"].mean() * 100
st.bar_chart(region)

st.header("🚚 Shipping Mode Analysis")
shipping = df.groupby("Shipping Mode")["Late_delivery_risk"].mean() * 100
st.bar_chart(shipping)

st.header("🤖 Model Information")
st.success("Machine Learning Model Loaded Successfully!")
st.write("Model: Random Forest Classifier")
st.write("Accuracy: 74.02%")

st.divider()

st.header("🤖 Predict Delivery Risk")
st.write("Enter order details to predict late delivery risk.")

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

categorical = [
    "Type",
    "Customer City",
    "Customer Country",
    "Customer Segment",
    "Department Name",
    "Market",
    "Order Region",
    "Order State",
    "Shipping Mode"
]

numeric = [
    "Days for shipment (scheduled)",
    "Benefit per order",
    "Sales per customer",
    "Category Id",
    "Product Category Id",
    "Product Price",
    "Order Item Discount",
    "Order Item Discount Rate",
    "Order Item Quantity",
    "Order Item Total",
    "Order Profit Per Order"
]

with st.form("prediction_form"):
    st.subheader("Order Details")

    input_data = {}

    for col in categorical:
        options = sorted(df[col].dropna().unique().tolist())
        input_data[col] = st.selectbox(col, options)

    for col in numeric:
        default = float(df[col].median())
        input_data[col] = st.number_input(
            col,
            value=default,
            step=0.1
        )

    predict = st.form_submit_button("Predict Delivery Risk")

if predict:
    input_df = pd.DataFrame([input_data], columns=features)

    prediction = model.predict(input_df)[0]

    if prediction == 1:
        st.error("⚠️ Late Delivery Risk Detected!")
    else:
        st.success("✅ No Late Delivery Risk Detected!")

    if hasattr(model, "predict_proba"):
        probability = model.predict_proba(input_df)[0]
        risk_index = list(model.classes_).index(1)
        st.metric(
            "Predicted Late Delivery Risk",
            f"{probability[risk_index] * 100:.2f}%"
        )

