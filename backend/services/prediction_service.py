
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd


# Locate the trained model artifact
MODEL_PATH = (
    Path(__file__).resolve().parents[2]
    / "artifacts"
    / "churnguard_xgboost_v1.joblib"
)


@lru_cache(maxsize=1)
def load_model():
    """Load and cache the trained churn prediction pipeline."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model artifact not found: {MODEL_PATH}"
        )

    model = joblib.load(MODEL_PATH)

    if not hasattr(model, "predict"):
        raise TypeError("Loaded model does not support predict().")

    if not hasattr(model, "predict_proba"):
        raise TypeError("Loaded model does not support predict_proba().")

    return model


def customer_to_model_input(customer):
    """Convert a database Customer object into model input format."""

    def to_yes_no(value):
        if value is None:
            return None
        return "Yes" if value else "No"

    customer_data = {
        "gender": customer.gender,
        "SeniorCitizen": (
            int(customer.senior_citizen)
            if customer.senior_citizen is not None
            else None
        ),
        "Partner": to_yes_no(customer.partner),
        "Dependents": to_yes_no(customer.dependents),
        "tenure": customer.tenure,
        "PhoneService": to_yes_no(customer.phone_service),
        "MultipleLines": customer.multiple_lines,
        "InternetService": customer.internet_service,
        "OnlineSecurity": customer.online_security,
        "OnlineBackup": customer.online_backup,
        "DeviceProtection": customer.device_protection,
        "TechSupport": customer.tech_support,
        "StreamingTV": customer.streaming_tv,
        "StreamingMovies": customer.streaming_movies,
        "Contract": customer.contract,
        "PaperlessBilling": to_yes_no(customer.paperless_billing),
        "PaymentMethod": customer.payment_method,
        "MonthlyCharges": (
            float(customer.monthly_charges)
            if customer.monthly_charges is not None
            else None
        ),
        "TotalCharges": (
            float(customer.total_charges)
            if customer.total_charges is not None
            else None
        )
    }

    return pd.DataFrame([customer_data])


def predict_churn(customer_data):
    """Generate churn predictions and risk classifications."""

    model = load_model()

    predictions = model.predict(customer_data)
    probabilities = model.predict_proba(customer_data)[:, 1]

    results = []

    for predicted, probability in zip(predictions, probabilities):

        if probability < 0.30:
            risk_level = "Low"

        elif probability < 0.60:
            risk_level = "Medium"

        else:
            risk_level = "High"

        results.append({
            "predicted_churn": bool(predicted),
            "churn_probability": float(probability),
            "risk_level": risk_level
        })

    return results
