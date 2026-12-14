
from pathlib import Path
from functools import lru_cache
from typing import Any

import joblib
import pandas as pd

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = FastAPI(
    title="AtmoGraph API",
    description="AI-powered Supply Chain Intelligence Platform",
    version="2.0.0"
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = PROJECT_ROOT / "models" / "atmo_model.pkl"

DATASET_PATH = (
    PROJECT_ROOT
    / "Data"
    / "Raw"
    / "DataCoSupplyChainDataset.csv"
)


# --------------------------------------------------
# LOAD MACHINE LEARNING MODEL
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


# --------------------------------------------------
# LOAD SHIPMENT DATASET
# --------------------------------------------------

@lru_cache(maxsize=1)
def get_dataset():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    return pd.read_csv(
        DATASET_PATH,
        encoding="latin1"
    )


# --------------------------------------------------
# REQUEST MODEL
# --------------------------------------------------

class PredictionRequest(BaseModel):

    features: dict[str, Any]


# --------------------------------------------------
# HOME ENDPOINT
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to AtmoGraph 2.0 API",
        "status": "online"
    }


# --------------------------------------------------
# HEALTH CHECK ENDPOINT
# --------------------------------------------------

@app.get("/api/health")
def health():

    return {
        "status": "healthy",
        "project": "AtmoGraph",
        "version": "2.0"
    }


# --------------------------------------------------
# MODEL INFORMATION ENDPOINT
# --------------------------------------------------

@app.get("/api/model-info")
def model_info():

    try:

        model = get_model()

        return {
            "model": "Random Forest Classifier",
            "features": list(model.feature_names_in_),
            "classes": [
                int(value)
                for value in model.classes_
            ]
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# SHIPMENT PREDICTION ENDPOINT
# --------------------------------------------------

@app.post("/api/predict")
def predict_delivery(request: PredictionRequest):

    try:

        model = get_model()

        expected_features = list(
            model.feature_names_in_
        )

        # Validate input features

        missing = [
            name
            for name in expected_features
            if name not in request.features
        ]

        extra = [
            name
            for name in request.features
            if name not in expected_features
        ]

        if missing or extra:

            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Invalid shipment features",
                    "missing_features": missing,
                    "unexpected_features": extra
                }
            )

        # Convert input into DataFrame

        input_data = pd.DataFrame(
            [request.features],
            columns=expected_features
        )

        # Generate prediction

        prediction = int(
            model.predict(input_data)[0]
        )

        # Calculate probabilities

        probabilities = model.predict_proba(
            input_data
        )[0]

        class_one_index = list(
            model.classes_
        ).index(1)

        late_probability = float(
            probabilities[class_one_index]
        )

        # Prediction confidence

        prediction_confidence = (
            late_probability
            if prediction == 1
            else 1 - late_probability
        )

        return {
            "prediction": prediction,

            "result": (
                "Late Delivery Risk"
                if prediction == 1
                else "No Late Delivery Risk"
            ),

            "late_delivery_probability": round(
                late_probability, 4
            ),

            "prediction_confidence_percentage": round(
                prediction_confidence * 100, 2
            )
        }

    except HTTPException:

        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# SHIPMENTS DATA ENDPOINT
# --------------------------------------------------

@app.get("/api/shipments")
def get_shipments(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0)
):

    try:

        df = get_dataset()

        # Actual columns available in the dataset

        columns = [
            "Order Id",
            "Customer City",
            "Customer Country",
            "Order Region",
            "Shipping Mode",
            "Days for shipment (scheduled)",
            "Delivery Status",
            "Late_delivery_risk"
        ]

        # Check required columns

        missing = [
            column
            for column in columns
            if column not in df.columns
        ]

        if missing:

            raise HTTPException(
                status_code=500,
                detail={
                    "message": "Required dataset columns are missing",
                    "missing_columns": missing
                }
            )

        # Get shipment records

        shipment_data = df[columns].iloc[
            offset:offset + limit
        ].copy()

        # Replace missing values

        shipment_data = shipment_data.fillna("")

        # Convert records into JSON-friendly format

        records = shipment_data.to_dict(
            orient="records"
        )

        return {
            "total_shipments": len(df),
            "returned_shipments": len(records),
            "limit": limit,
            "offset": offset,
            "shipments": records
        }

    except HTTPException:

        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# SHIPMENT STATISTICS ENDPOINT
# --------------------------------------------------

@app.get("/api/shipment-stats")
def shipment_stats():

    try:

        df = get_dataset()

        return {
            "total_shipments": int(len(df)),

            "late_shipments": int(
                (df["Late_delivery_risk"] == 1).sum()
            ),

            "on_time_shipments": int(
                (df["Late_delivery_risk"] == 0).sum()
            ),

            "late_delivery_percentage": round(
                float(
                    (df["Late_delivery_risk"] == 1).mean()
                    * 100
                ),
                2
            )
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
