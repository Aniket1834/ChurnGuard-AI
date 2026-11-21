
import joblib
import shap
import pandas as pd
from functools import lru_cache
from pathlib import Path

MODEL_PATH = (
    Path(__file__).resolve().parents[2]
    / "artifacts"
    / "churnguard_xgboost_v1.joblib"
)


@lru_cache(maxsize=1)
def load_explainer():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model artifact not found: {MODEL_PATH}"
        )

    model = joblib.load(MODEL_PATH)

    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["classifier"]

    explainer = shap.TreeExplainer(classifier)

    return model, preprocessor, explainer


def explain_prediction(customer_data: pd.DataFrame):
    model, preprocessor, explainer = load_explainer()

    transformed_data = preprocessor.transform(customer_data)

    shap_values = explainer(transformed_data)

    feature_names = preprocessor.get_feature_names_out()

    values = shap_values.values[0]

    explanation = pd.DataFrame({
        "feature": feature_names,
        "shap_value": values
    })

    explanation["impact"] = explanation["shap_value"].apply(
        lambda value: (
            "Increases churn risk"
            if value > 0
            else "Decreases churn risk"
        )
    )

    explanation["absolute_impact"] = (
        explanation["shap_value"].abs()
    )

    explanation = explanation.sort_values(
        by="absolute_impact",
        ascending=False
    )

    probability = float(
        model.predict_proba(customer_data)[0][1]
    )

    return {
        "churn_probability": probability,
        "top_factors": explanation.head(10).to_dict(
            orient="records"
        )
    }
