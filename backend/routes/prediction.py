
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, case
from sqlalchemy.orm import Session

from backend.database.dependencies import get_db
from backend.models.customer import Customer
from backend.models.prediction import Prediction

from backend.schemas.prediction import PredictionResponse
from backend.schemas.prediction_list import PredictionListResponse
from backend.schemas.prediction_summary import PredictionSummaryResponse
from backend.schemas.prediction_history import PredictionHistoryResponse
from backend.schemas.risk_dashboard import (
    RiskDashboardResponse,
    RiskCategorySummary
)
from backend.schemas.risk_customer import RiskCustomerResponse

from backend.core.dependencies import get_current_user

from backend.services.prediction_service import (
    customer_to_model_input,
    predict_churn
)

from ml.explainability.shap_explainer import explain_prediction


router = APIRouter(
    prefix="/api/predictions",
    tags=["Churn Predictions"]
)

MODEL_VERSION = "churnguard_xgboost_v1"


# =====================================================
# 1. INDIVIDUAL CUSTOMER PREDICTION API
# =====================================================

@router.get(
    "/customer/{customer_id}",
    response_model=PredictionResponse
)
def get_customer_prediction(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer = (
        db.query(Customer)
        .filter(
            Customer.customer_id == customer_id,
            Customer.is_active == True
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    prediction = (
        db.query(Prediction)
        .filter(Prediction.customer_id == customer.id)
        .order_by(
            Prediction.predicted_at.desc(),
            Prediction.id.desc()
        )
        .first()
    )

    if not prediction:
        raise HTTPException(
            status_code=404,
            detail="Prediction not found for this customer"
        )

    return prediction


# =====================================================
# 2. GENERATE AND STORE INDIVIDUAL PREDICTION API
# =====================================================

@router.post(
    "/customer/{customer_id}/predict",
    response_model=PredictionResponse
)
def generate_customer_prediction(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer = (
        db.query(Customer)
        .filter(
            Customer.customer_id == customer_id,
            Customer.is_active == True
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    try:
        customer_data = customer_to_model_input(customer)
        result = predict_churn(customer_data)[0]

        new_prediction = Prediction(
            customer_id=customer.id,
            predicted_churn=result["predicted_churn"],
            churn_probability=result["churn_probability"],
            risk_level=result["risk_level"],
            model_version=MODEL_VERSION
        )

        db.add(new_prediction)
        db.commit()
        db.refresh(new_prediction)

        return new_prediction

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to generate customer prediction"
        )


# =====================================================
# 3. CUSTOMER SHAP EXPLANATION API
# =====================================================

@router.get(
    "/customer/{customer_id}/explanation"
)
def get_customer_explanation(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer = (
        db.query(Customer)
        .filter(
            Customer.customer_id == customer_id,
            Customer.is_active == True
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    try:
        customer_data = customer_to_model_input(customer)

        explanation = explain_prediction(customer_data)

        return {
            "customer_id": customer.customer_id,
            "model_version": MODEL_VERSION,
            "churn_probability": explanation["churn_probability"],
            "top_factors": explanation["top_factors"]
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to generate SHAP explanation"
        )


# =====================================================
# 4. BATCH CUSTOMER PREDICTIONS API
# =====================================================

@router.get(
    "/",
    response_model=list[PredictionListResponse]
)
def get_all_predictions(
    risk_level: Optional[str] = Query(default=None),
    predicted_churn: Optional[bool] = Query(default=None),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    query = (
        db.query(Prediction, Customer.customer_id)
        .join(
            Customer,
            Prediction.customer_id == Customer.id
        )
        .filter(Customer.is_active == True)
    )

    if risk_level is not None:
        risk_level = risk_level.strip().capitalize()

        if risk_level not in ["Low", "Medium", "High"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid risk level. Use Low, Medium, or High."
            )

        query = query.filter(
            Prediction.risk_level == risk_level
        )

    if predicted_churn is not None:
        query = query.filter(
            Prediction.predicted_churn == predicted_churn
        )

    results = (
        query
        .order_by(
            Prediction.predicted_at.desc(),
            Prediction.id.desc()
        )
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [
        PredictionListResponse(
            id=prediction.id,
            customer_id=prediction.customer_id,
            customer_identifier=customer_identifier,
            predicted_churn=prediction.predicted_churn,
            churn_probability=prediction.churn_probability,
            risk_level=prediction.risk_level,
            model_version=prediction.model_version,
            predicted_at=prediction.predicted_at
        )
        for prediction, customer_identifier in results
    ]


# =====================================================
# 5. PREDICTION SUMMARY API
# =====================================================

@router.get(
    "/summary",
    response_model=PredictionSummaryResponse
)
def get_prediction_summary(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    summary = (
        db.query(
            func.count(Prediction.id).label("total_predictions"),

            func.sum(
                case(
                    (Prediction.predicted_churn == True, 1),
                    else_=0
                )
            ).label("predicted_churn"),

            func.sum(
                case(
                    (Prediction.predicted_churn == False, 1),
                    else_=0
                )
            ).label("predicted_no_churn"),

            func.sum(
                case(
                    (Prediction.risk_level == "Low", 1),
                    else_=0
                )
            ).label("low_risk"),

            func.sum(
                case(
                    (Prediction.risk_level == "Medium", 1),
                    else_=0
                )
            ).label("medium_risk"),

            func.sum(
                case(
                    (Prediction.risk_level == "High", 1),
                    else_=0
                )
            ).label("high_risk"),

            func.avg(
                Prediction.churn_probability
            ).label("average_churn_probability")
        )
        .join(
            Customer,
            Prediction.customer_id == Customer.id
        )
        .filter(Customer.is_active == True)
        .one()
    )

    return PredictionSummaryResponse(
        total_predictions=summary.total_predictions or 0,
        predicted_churn=summary.predicted_churn or 0,
        predicted_no_churn=summary.predicted_no_churn or 0,
        low_risk=summary.low_risk or 0,
        medium_risk=summary.medium_risk or 0,
        high_risk=summary.high_risk or 0,
        average_churn_probability=float(
            summary.average_churn_probability or 0
        )
    )


# =====================================================
# 6. CUSTOMER PREDICTION HISTORY API
# =====================================================

@router.get(
    "/customer/{customer_id}/history",
    response_model=list[PredictionHistoryResponse]
)
def get_customer_prediction_history(
    customer_id: str,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    customer = (
        db.query(Customer)
        .filter(
            Customer.customer_id == customer_id,
            Customer.is_active == True
        )
        .first()
    )

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    history = (
        db.query(Prediction)
        .filter(Prediction.customer_id == customer.id)
        .order_by(
            Prediction.predicted_at.desc(),
            Prediction.id.desc()
        )
        .offset(skip)
        .limit(limit)
        .all()
    )

    return history


# =====================================================
# 7. CUSTOMER RISK DASHBOARD API
# =====================================================

@router.get(
    "/risk-dashboard",
    response_model=RiskDashboardResponse
)
def get_risk_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    latest_predictions = (
        db.query(
            Prediction.customer_id.label("customer_id"),
            func.max(Prediction.id).label("latest_prediction_id")
        )
        .group_by(Prediction.customer_id)
        .subquery()
    )

    risk_results = (
        db.query(
            Prediction.risk_level,
            func.count(Prediction.id).label("customer_count"),
            func.avg(
                Prediction.churn_probability
            ).label("average_churn_probability")
        )
        .join(
            latest_predictions,
            Prediction.id == latest_predictions.c.latest_prediction_id
        )
        .join(
            Customer,
            Prediction.customer_id == Customer.id
        )
        .filter(Customer.is_active == True)
        .group_by(Prediction.risk_level)
        .all()
    )

    risk_counts = {
        "Low": 0,
        "Medium": 0,
        "High": 0
    }

    risk_distribution = []

    for result in risk_results:
        risk_counts[result.risk_level] = result.customer_count

        risk_distribution.append(
            RiskCategorySummary(
                risk_level=result.risk_level,
                customer_count=result.customer_count,
                average_churn_probability=float(
                    result.average_churn_probability or 0
                )
            )
        )

    total_customers = sum(risk_counts.values())

    return RiskDashboardResponse(
        total_customers=total_customers,
        low_risk=risk_counts["Low"],
        medium_risk=risk_counts["Medium"],
        high_risk=risk_counts["High"],
        risk_distribution=risk_distribution
    )


# =====================================================
# 8. RISK-BASED CUSTOMER LISTING API
# =====================================================

@router.get(
    "/risk-customers",
    response_model=list[RiskCustomerResponse]
)
def get_risk_customers(
    risk_level: str = Query(
        ...,
        pattern="^(Low|Medium|High)$"
    ),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    latest_predictions = (
        db.query(
            Prediction.customer_id.label("customer_id"),
            func.max(Prediction.id).label("latest_prediction_id")
        )
        .group_by(Prediction.customer_id)
        .subquery()
    )

    query = (
        db.query(
            Customer.id,
            Customer.customer_id,
            Customer.gender,
            Customer.tenure,
            Customer.contract,
            Customer.internet_service,
            Customer.monthly_charges,
            Prediction.predicted_churn,
            Prediction.churn_probability,
            Prediction.risk_level,
            Prediction.model_version,
            Prediction.predicted_at,
            Prediction.id.label("prediction_id")
        )
        .join(
            latest_predictions,
            Customer.id == latest_predictions.c.customer_id
        )
        .join(
            Prediction,
            Prediction.id == latest_predictions.c.latest_prediction_id
        )
        .filter(
            Customer.is_active == True,
            Prediction.risk_level == risk_level
        )
    )

    results = (
        query
        .order_by(
            Prediction.churn_probability.desc(),
            Prediction.id.desc()
        )
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [
        RiskCustomerResponse(
            id=row.id,
            customer_id=row.customer_id,
            gender=row.gender,
            tenure=row.tenure,
            contract=row.contract,
            internet_service=row.internet_service,
            monthly_charges=(
                float(row.monthly_charges)
                if row.monthly_charges is not None
                else None
            ),
            predicted_churn=row.predicted_churn,
            churn_probability=row.churn_probability,
            risk_level=row.risk_level,
            model_version=row.model_version,
            predicted_at=row.predicted_at
        )
        for row in results
    ]
