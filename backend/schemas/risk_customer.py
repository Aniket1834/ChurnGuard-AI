from datetime import datetime
from pydantic import BaseModel, ConfigDict


class RiskCustomerResponse(BaseModel):
    id: int
    customer_id: str
    gender: str | None
    tenure: int
    contract: str | None
    internet_service: str | None
    monthly_charges: float | None
    predicted_churn: bool
    churn_probability: float
    risk_level: str
    model_version: str
    predicted_at: datetime

    model_config = ConfigDict(from_attributes=True)