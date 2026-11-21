
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PredictionHistoryResponse(BaseModel):
    id: int
    customer_id: int
    predicted_churn: bool
    churn_probability: float
    risk_level: str
    model_version: str
    predicted_at: datetime

    model_config = ConfigDict(from_attributes=True)
