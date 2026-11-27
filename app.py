
import streamlit as st
import pandas as pd
import joblib

# Page configuration
st.set_page_config(
    page_title="AtmoGraph",
    page_icon="🌐",
    layout="wide"
)

# Custom blue and white design
st.markdown("""
<style>
.stApp {
    background-color: #F4F8FF;
}
h1, h2, h3 {
    color: #174EA6;
}
.metric-card {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border-left: 5px solid #2563EB;
}
.stButton button {
    background-color: #2563EB;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# Load data and model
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

# Header
st.title("🌐 AtmoGraph")
st.subheader("Supply Chain Ripple Effect Predictor")
st.caption("Data-driven insights for smarter supply chain decisions.")

st.divider()



# Dashboard metrics
st.header("📊 Supply Chain Overview")

total = len(df)
high_risk = int(df["Late_delivery_risk"].sum())
safe_orders = total - high_risk
risk = (high_risk / total) * 100

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Orders", f"{total:,}")
c2.metric("High-Risk Orders", f"{high_risk:,}")
c3.metric("Safe Orders", f"{safe_orders:,}")
c4.metric("Late Delivery Risk", f"{risk:.2f}%")

st.progress(risk / 100)

st.divider()


# Shipping Mode Analysis
st.header("🚚 Shipping Mode Analysis")
st.write("Compare late delivery risk across shipping methods.")

shipping = (
    df.groupby("Shipping Mode")["Late_delivery_risk"]
    .mean().mul(100)
    .sort_values(ascending=False)
)

st.bar_chart(shipping)

st.subheader("Shipping Risk Details")
st.dataframe(
    shipping.rename("Late Delivery Risk (%)").round(2),
    use_container_width=True
)

st.divider()

# Regional analysis
st.header("🌍 Regional Risk Analysis")
st.write("Regions ranked by late delivery risk.")

region = (
    df.groupby("Order Region")["Late_delivery_risk"]
    .mean().mul(100)
    .sort_values(ascending=False)
)

st.bar_chart(region.head(10))

st.caption("Showing the 10 regions with the highest late delivery risk.")

# Risk distribution
st.header("📈 Delivery Risk Distribution")

distribution = (
    df["Late_delivery_risk"]
    .value_counts()
    .reindex([0, 1], fill_value=0)
)

distribution.index = ["No Risk", "Risk"]
st.bar_chart(distribution)

st.divider()

# Prediction section
st.header("🤖 Predict Delivery Risk")
st.write("Enter order details to predict late-delivery risk.")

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
    st.subheader("Order Information")

    input_data = {}

    col1, col2 = st.columns(2)

    with col1:
        for feature in categorical[:4]:
            options = sorted(df[feature].dropna().unique().tolist())
            input_data[feature] = st.selectbox(feature, options)

        for feature in numeric[:6]:
            input_data[feature] = st.number_input(
                feature,
                value=float(df[feature].median())
            )

    with col2:
        for feature in categorical[4:]:
            options = sorted(df[feature].dropna().unique().tolist())
            input_data[feature] = st.selectbox(feature, options)

        for feature in numeric[6:]:
            input_data[feature] = st.number_input(
                feature,
                value=float(df[feature].median())
            )

    predict = st.form_submit_button("🔍 Predict Delivery Risk")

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
