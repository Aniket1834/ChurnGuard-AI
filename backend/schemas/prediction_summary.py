
from pydantic import BaseModel, ConfigDict


class PredictionSummaryResponse(BaseModel):
    total_predictions: int
    predicted_churn: int
    predicted_no_churn: int

    low_risk: int
    medium_risk: int
    high_risk: int

    average_churn_probability: float

    model_config = ConfigDict(from_attributes=True)
