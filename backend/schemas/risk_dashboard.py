
from pydantic import BaseModel, ConfigDict


class RiskCategorySummary(BaseModel):
    risk_level: str
    customer_count: int
    average_churn_probability: float


class RiskDashboardResponse(BaseModel):
    total_customers: int
    low_risk: int
    medium_risk: int
    high_risk: int
    risk_distribution: list[RiskCategorySummary]

    model_config = ConfigDict(from_attributes=True)
