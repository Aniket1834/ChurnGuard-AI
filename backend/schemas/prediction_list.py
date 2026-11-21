
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PredictionListResponse(BaseModel):
    id: int
    customer_id: int
    customer_identifier: str
    predicted_churn: bool
    churn_probability: float
    risk_level: str
    model_version: str
    predicted_at: datetime

    model_config = ConfigDict(from_attributes=True)
