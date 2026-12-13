import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="AtmoGraph | AI Intelligence",
    page_icon="🌌",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# FUTURISTIC DESIGN SYSTEM
# =====================================================

st.markdown("""
<style>

/* Main background */
.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, rgba(48, 50, 150, 0.22), transparent 38%),
        radial-gradient(ellipse at 90% 10%, rgba(0, 180, 255, 0.12), transparent 35%),
        #080d1b;
    color: #edf2ff;
}

/* Remove Streamlit's top header gap and tighten page spacing */
[data-testid="stHeader"] {
    background: transparent !important;
    height: 0 !important;
    min-height: 0 !important;
}

[data-testid="stToolbar"] {
    right: 1rem;
}

[data-testid="stMainBlockContainer"],
.block-container {
    padding-top: 0.5rem !important;
    padding-bottom: 2rem !important;
    max-width: 100% !important;
}

/* Keep the main app background visible behind the top area */
[data-testid="stAppViewContainer"] {
    background: #080d1b;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #11182d, #0b1020);
    border-right: 1px solid rgba(110, 130, 255, 0.2);
}

[data-testid="stSidebar"] * {
    color: #dce6ff;
}

/* Headings */
h1, h2, h3 {
    color: #f4f7ff !important;
    font-weight: 750 !important;
}

p, label, .stMarkdown {
    color: #c2cce4;
}

/* Hero section */
.hero {
    padding: 35px;
    border-radius: 22px;
    background: linear-gradient(
        115deg,
        rgba(44, 58, 150, 0.65),
        rgba(14, 27, 65, 0.9),
        rgba(89, 39, 153, 0.5)
    );
    border: 1px solid rgba(112, 135, 255, 0.35);
    box-shadow: 0 0 35px rgba(65, 90, 255, 0.12);
    margin-bottom: 25px;
}

.hero-tag {
    color: #65e5ff;
    letter-spacing: 3px;
    font-size: 12px;
    font-weight: 800;
}

.hero h1 {
    font-size: 42px;
    margin: 10px 0;
    background: linear-gradient(90deg, #ffffff, #79ddff, #b995ff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    color: #c6d5f5;
    font-size: 16px;
}

/* KPI cards */
.kpi-card {
    background: linear-gradient(
        145deg,
        rgba(27, 40, 75, 0.95),
        rgba(15, 23, 45, 0.95)
    );
    border: 1px solid rgba(102, 125, 255, 0.3);
    border-radius: 17px;
    padding: 22px;
    min-height: 145px;
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.2);
}

.kpi-card:hover {
    border-color: #6c8cff;
    box-shadow: 0 0 22px rgba(80, 115, 255, 0.2);
}

.kpi-icon {
    font-size: 25px;
}

.kpi-label {
    color: #a9b9da;
    font-size: 13px;
    margin-top: 12px;
}

.kpi-value {
    color: #ffffff;
    font-size: 29px;
    font-weight: 800;
    margin-top: 5px;
}

.kpi-blue .kpi-value { color: #63d9ff; }
.kpi-purple .kpi-value { color: #bd9aff; }
.kpi-pink .kpi-value { color: #ff92ce; }
.kpi-green .kpi-value { color: #61edc0; }

/* Section labels */
.section-label {
    color: #7edfff;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 5px;
}

.section-heading {
    color: #ffffff;
    font-size: 23px;
    font-weight: 750;
    margin-bottom: 15px;
}

/* Info panels */
.info-panel {
    background: rgba(20, 31, 57, 0.8);
    border: 1px solid rgba(112, 135, 255, 0.22);
    padding: 20px;
    border-radius: 15px;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg, #3867ff, #8b5cf6);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    padding: 10px 18px;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(90deg, #5684ff, #a77aff);
    color: white;
    border: none;
    box-shadow: 0 0 18px rgba(111, 107, 255, 0.4);
}

/* Inputs */
div[data-baseweb="select"] > div,
.stNumberInput input {
    background-color: #151f38;
    color: white;
    border-color: #34466c;
}

/* Dataframes */
[data-testid="stDataFrame"] {
    border: 1px solid #293858;
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: rgba(112, 135, 255, 0.2);
}

/* Footer */
.footer {
    text-align: center;
    padding: 25px;
    color: #7788ad;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# LOAD DATA AND MODEL
# =====================================================

@st.cache_data
def load_data():
    return pd.read_csv(
        "Data/Raw/DataCoSupplyChainDataset.csv",
        encoding="latin1"
    )


@st.cache_resource
def load_model():
    return joblib.load("models/atmo_model.pkl")


try:
    df = load_data()
    model = load_model()

except Exception as e:
    st.error(f"Unable to load dataset or model: {e}")
    st.stop()


# =====================================================
# REUSABLE FUNCTIONS
# =====================================================

def hero(title, subtitle, tag="ATMO GRAPH / INTELLIGENCE"):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-tag">{tag}</div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def section(title, subtitle=None):
    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )
    if subtitle:
        st.caption(subtitle)


def kpi(icon, label, value, style="kpi-blue"):
    st.markdown(f"""
    <div class="kpi-card {style}">
        <div class="kpi-icon">{icon}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def chart_style(fig, height=390):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(12,20,40,0.75)",
        font=dict(
            family="Arial",
            color="#e5edff",
            size=13
        ),
        title_font=dict(
            color="#ffffff",
            size=19
        ),
        height=height,
        margin=dict(l=20, r=20, t=65, b=35),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#dce6ff")
        ),
        hoverlabel=dict(
            bgcolor="#17264a",
            font_color="white"
        )
    )
    fig.update_xaxes(
        gridcolor="rgba(130,150,210,0.12)",
        zerolinecolor="rgba(130,150,210,0.2)"
    )
    fig.update_yaxes(
        gridcolor="rgba(130,150,210,0.12)",
        zerolinecolor="rgba(130,150,210,0.2)"
    )
    return fig


# =====================================================
# GLOBAL METRICS
# =====================================================

total_orders = len(df)
late_orders = int(df["Late_delivery_risk"].sum())
safe_orders = total_orders - late_orders

risk_rate = (
    late_orders / total_orders * 100
    if total_orders else 0
)

regional = (
    df.groupby("Order Region")["Late_delivery_risk"]
    .mean()
    .mul(100)
    .sort_values(ascending=False)
    .reset_index()
)

regional.columns = ["Region", "Risk Rate"]


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="text-align:center; padding:18px 5px;">
        <div style="font-size:43px;">🌌</div>
        <div style="font-size:24px;font-weight:850;color:white;">
            AtmoGraph
        </div>
        <div style="font-size:10px;letter-spacing:2px;color:#72dfff;">
            SUPPLY CHAIN AI
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Executive Overview",
            "Regional Intelligence",
            "Explainable AI",
            "AI Risk Predictor"
        ]
    )

    st.divider()

    st.markdown("""
    <div class="info-panel">
        <div style="color:#65dfff;font-weight:800;">
            SYSTEM STATUS
        </div>
        <p style="margin-bottom:0;">
            🟢 Dataset Loaded<br>
            🟢 ML Model Ready<br>
            🟢 Analytics Active
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.caption("AtmoGraph • AI Analytics Platform")


# =====================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =====================================================

if page == "Executive Overview":

    hero(
        "See Beyond The Supply Chain.",
        "Predict delivery risks. Discover hidden patterns. Make smarter supply chain decisions."
    )

    st.markdown(
        '<div class="section-label">LIVE ANALYTICS / OVERVIEW</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi("📦", "TOTAL SHIPMENTS", f"{total_orders:,}", "kpi-blue")

    with c2:
        kpi("⚠️", "AT-RISK SHIPMENTS", f"{late_orders:,}", "kpi-pink")

    with c3:
        kpi("✅", "NO-RISK SHIPMENTS", f"{safe_orders:,}", "kpi-green")

    with c4:
        kpi("📈", "OVERALL RISK RATE", f"{risk_rate:.2f}%", "kpi-purple")

    st.write("")
    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        section("Delivery Risk Breakdown")

        distribution = (
            df["Late_delivery_risk"]
            .value_counts()
            .reindex([0, 1], fill_value=0)
        )

        fig = go.Figure(data=[
            go.Pie(
                labels=["No Risk", "At Risk"],
                values=distribution.values,
                hole=0.65,
                marker=dict(
                    colors=["#27d9b0", "#a36bff"],
                    line=dict(color="#101a32", width=4)
                ),
                textinfo="label+percent",
                textfont=dict(size=13, color="white")
            )
        ])

        fig.update_layout(
            annotations=[dict(
                text=f"{risk_rate:.1f}%<br>Risk",
                x=0.5, y=0.5,
                font=dict(size=23, color="#ffffff"),
                showarrow=False
            )]
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    with col2:
        section("Top 10 High-Risk Regions")

        top_regions = regional.head(10).sort_values("Risk Rate")

        fig = px.bar(
            top_regions,
            x="Risk Rate",
            y="Region",
            orientation="h",
            color="Risk Rate",
            color_continuous_scale=[
                "#3346c8",
                "#7562ff",
                "#d16bff"
            ],
            text=top_regions["Risk Rate"].map(
                lambda x: f"{x:.1f}%"
            )
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(
            coloraxis_showscale=False,
            xaxis_title="Late Delivery Risk (%)",
            yaxis_title=""
        )

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    st.divider()

    col3, col4 = st.columns(2)

    with col3:
        section("Shipping Mode Intelligence")

        shipping = (
            df.groupby("Shipping Mode")["Late_delivery_risk"]
            .mean()
            .mul(100)
            .reset_index()
        )

        shipping.columns = ["Shipping Mode", "Risk Rate"]

        fig = px.bar(
            shipping,
            x="Shipping Mode",
            y="Risk Rate",
            color="Shipping Mode",
            color_discrete_sequence=[
                "#4c8dff",
                "#a16bff",
                "#29d9c2",
                "#ff79bd"
            ],
            text=shipping["Risk Rate"].map(
                lambda x: f"{x:.1f}%"
            )
        )

        fig.update_traces(textposition="outside")

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    with col4:
        section("Delivery Delay Severity")

        delay = (
            df["Days for shipping (real)"]
            - df["Days for shipment (scheduled)"]
        )

        severity = pd.cut(
            delay,
            bins=[
                float("-inf"), 0, 2, 5, float("inf")
            ],
            labels=[
                "On Time / Early",
                "Minor Delay",
                "Moderate Delay",
                "Severe Delay"
            ]
        )

        severity_counts = (
            severity.value_counts()
            .reindex([
                "On Time / Early",
                "Minor Delay",
                "Moderate Delay",
                "Severe Delay"
            ], fill_value=0)
            .reset_index()
        )

        severity_counts.columns = [
            "Delay Level", "Shipments"
        ]

        fig = px.bar(
            severity_counts,
            x="Delay Level",
            y="Shipments",
            color="Delay Level",
            color_discrete_sequence=[
                "#20d9a5",
                "#4b9cff",
                "#a16bff",
                "#ff639c"
            ],
            text="Shipments"
        )

        fig.update_traces(textposition="outside")

        st.plotly_chart(
            chart_style(fig),
            use_container_width=True
        )

    st.divider()

    section("🚨 High-Risk Supply Chain Alerts")

    alerts = regional.head(5).copy()

    alerts["Risk Rate"] = alerts["Risk Rate"].map(
        lambda x: f"{x:.2f}%"
    )

    st.dataframe(
        alerts,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇ Download Regional Risk Report",
        data=regional.to_csv(index=False).encode("utf-8"),
        file_name="atmo_regional_risk.csv",
        mime="text/csv"
    )


# =====================================================
# PAGE 2: REGIONAL INTELLIGENCE
# =====================================================

elif page == "Regional Intelligence":

    hero(
        "Regional Intelligence",
        "Explore geographical risk patterns and discover supply chain ripple effects.",
        "ATMO GRAPH / REGIONAL ANALYTICS"
    )

    regions = sorted(
        df["Order Region"].dropna().unique().tolist()
    )

    selected_region = st.selectbox(
        "Choose a region",
        ["All Regions"] + regions
    )

    if selected_region == "All Regions":
        filtered = df.copy()
    else:
        filtered = df[
            df["Order Region"] == selected_region
        ].copy()

    filtered_risk = (
        filtered["Late_delivery_risk"].mean() * 100
        if len(filtered) else 0
    )

    a, b, c = st.columns(3)

    with a:
        kpi("🌍", "SELECTED SHIPMENTS", f"{len(filtered):,}")

    with b:
        kpi("⚡", "REGIONAL RISK", f"{filtered_risk:.2f}%", "kpi-purple")

    with c:
        kpi("📍", "REGIONS AVAILABLE", str(filtered["Order Region"].nunique()), "kpi-green")

    st.divider()

    section("Regional Risk Comparison")

    region_data = (
        filtered.groupby("Order Region")["Late_delivery_risk"]
        .mean()
        .mul(100)
        .reset_index()
    )

    region_data.columns = ["Region", "Risk Rate"]

    fig = px.bar(
        region_data.sort_values("Risk Rate"),
        x="Risk Rate",
        y="Region",
        orientation="h",
        color="Risk Rate",
        color_continuous_scale=[
            "#315bdb", "#9465ff", "#f26bb8"
        ],
        text=region_data.sort_values("Risk Rate")["Risk Rate"].map(
            lambda x: f"{x:.1f}%"
        )
    )

    fig.update_traces(textposition="outside", cliponaxis=False)

    st.plotly_chart(
        chart_style(fig, 450),
        use_container_width=True
    )

    st.divider()

    category_column = (
        "Category Name"
        if "Category Name" in filtered.columns
        else "Department Name"
    )

    section("Supply Chain Ripple Effect Heatmap")

    category_counts = (
        filtered[category_column]
        .value_counts()
        .head(12)
        .index
    )

    heat_data = filtered[
        filtered[category_column].isin(category_counts)
    ]

    pivot = heat_data.pivot_table(
        index="Order Region",
        columns=category_column,
        values="Late_delivery_risk",
        aggfunc="mean"
    ) * 100

    if not pivot.empty:

        fig = px.imshow(
            pivot,
            color_continuous_scale=[
                "#142b5a",
                "#4169e1",
                "#9565ff",
                "#f06ab8"
            ],
            labels={
                "x": "Product Category",
                "y": "Region",
                "color": "Risk %"
            },
            aspect="auto",
            text_auto=".1f"
        )

        st.plotly_chart(
            chart_style(fig, 480),
            use_container_width=True
        )

    st.divider()

    section("Regional Shipment Details")

    details = (
        filtered.groupby("Order Region")
        .agg(
            Shipments=("Late_delivery_risk", "count"),
            Risk_Rate=("Late_delivery_risk", "mean")
        )
        .reset_index()
    )

    details["Risk_Rate"] = (
        details["Risk_Rate"] * 100
    ).round(2)

    st.dataframe(
        details,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇ Download Regional Analysis",
        data=details.to_csv(index=False).encode("utf-8"),
        file_name="regional_analysis.csv",
        mime="text/csv"
    )


# =====================================================
# PAGE 3: EXPLAINABLE AI
# =====================================================

elif page == "Explainable AI":

    hero(
        "Inside The AI Brain",
        "Understand which factors influence the model's delivery-risk predictions.",
        "ATMO GRAPH / EXPLAINABLE AI"
    )

    importance_path = Path("results/feature_importance.csv")

    if importance_path.exists():

        importance_df = pd.read_csv(importance_path)

        importance_df = importance_df.sort_values(
            "Importance", ascending=False
        )

        top_feature = importance_df.iloc[0]

        a, b = st.columns(2)

        with a:
            kpi(
                "🧠",
                "MOST IMPORTANT FEATURE",
                str(top_feature["Feature"]),
                "kpi-purple"
            )

        with b:
            kpi(
                "📊",
                "FEATURES ANALYSED",
                str(len(importance_df)),
                "kpi-blue"
            )

        st.divider()

        section("AI Feature Importance Ranking")

        plot_df = importance_df.sort_values("Importance")

        fig = px.bar(
            plot_df,
            x="Importance",
            y="Feature",
            orientation="h",
            color="Importance",
            color_continuous_scale=[
                "#315bdb",
                "#8d61ff",
                "#ee76c8"
            ],
            text=plot_df["Importance"].map(
                lambda x: f"{x:.4f}"
            )
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False
        )

        st.plotly_chart(
            chart_style(fig, 550),
            use_container_width=True
        )

        st.divider()

        section("Feature Importance Data")

        st.dataframe(
            importance_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇ Download Feature Importance",
            data=importance_df.to_csv(index=False).encode("utf-8"),
            file_name="feature_importance.csv",
            mime="text/csv"
        )

    else:
        st.warning(
            "Feature importance report not found. "
            "Run src/feature_importance.py first."
        )


# =====================================================
# PAGE 4: AI RISK PREDICTOR
# =====================================================

elif page == "AI Risk Predictor":

    hero(
        "AI Risk Prediction Lab",
        "Simulate an order and let the trained machine learning model estimate delivery risk.",
        "ATMO GRAPH / PREDICTIVE ENGINE"
    )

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

    st.markdown("""
    <div class="info-panel">
        <b style="color:#73dfff;">⚡ PREDICTION ENGINE READY</b>
        <p>Enter the order information below to generate a delivery-risk estimate.</p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    with st.form("prediction_form"):

        st.subheader("📦 Order Information")

        input_data = {}

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("#### Customer & Order Details")

            for feature in categorical[:4]:

                options = sorted(
                    df[feature].dropna().unique().tolist()
                )

                input_data[feature] = st.selectbox(
                    feature,
                    options
                )

            st.markdown("#### Shipment & Product Values")

            for feature in numeric[:6]:

                input_data[feature] = st.number_input(
                    feature,
                    value=float(df[feature].median())
                )

        with col2:

            st.markdown("#### Market & Shipping Details")

            for feature in categorical[4:]:

                options = sorted(
                    df[feature].dropna().unique().tolist()
                )

                input_data[feature] = st.selectbox(
                    feature,
                    options
                )

            st.markdown("#### Additional Product Values")

            for feature in numeric[6:]:

                input_data[feature] = st.number_input(
                    feature,
                    value=float(df[feature].median())
                )

        predict = st.form_submit_button(
            "🚀 ANALYSE DELIVERY RISK",
            use_container_width=True
        )

    
    if "prediction_history" not in st.session_state:
        st.session_state.prediction_history = []

    if predict:

        input_df = pd.DataFrame(
            [input_data],
            columns=features
        )

        prediction = model.predict(input_df)[0]
        probabilities = model.predict_proba(input_df)[0]

        risk_index = list(model.classes_).index(1)
        risk_probability = probabilities[risk_index] * 100

        result = {
            "Prediction": "AT RISK" if prediction == 1 else "LOW RISK",
            "Risk Probability (%)": round(risk_probability, 2),
            **input_data
        }

        st.session_state.prediction_history.append(result)

        st.divider()
        section("AI Prediction Results")

        c1, c2 = st.columns(2)

        with c1:
            kpi(
                "🎯",
                "PREDICTED RISK PROBABILITY",
                f"{risk_probability:.2f}%",
                "kpi-pink"
            )

        with c2:
            kpi(
                "🤖",
                "MODEL DECISION",
                result["Prediction"],
                "kpi-purple" if prediction == 1 else "kpi-green"
            )

        st.write("")

        st.progress(
            float(risk_probability / 100),
            text="Late delivery risk probability"
        )

        if prediction == 1:
            st.error(
                "⚠️ Late delivery risk detected. "
                "Review the shipping plan and order conditions."
            )
        else:
            st.success(
                "✅ The model predicts no late delivery risk for this order."
            )

        st.caption(
            "This is a machine learning estimate based on the supplied inputs, "
            "not a guarantee of the actual delivery outcome."
        )

    if st.session_state.prediction_history:

        st.divider()
        section("Prediction History")

        history_df = pd.DataFrame(
            st.session_state.prediction_history
        )

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Prediction History",
            data=history_df.to_csv(index=False).encode("utf-8"),
            file_name="atmo_prediction_history.csv",
            mime="text/csv",
            use_container_width=True
        )



# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    🌌 <b>ATMO GRAPH</b><br>
    AI-POWERED SUPPLY CHAIN INTELLIGENCE<br>
    <span style="color:#53658b;">
        Predict • Analyse • Understand • Optimise
    </span>
</div>
""", unsafe_allow_html=True)