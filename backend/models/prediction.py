
from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Enum,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.base import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False, index=True
    )

    predicted_churn: Mapped[bool] = mapped_column(
        nullable=False
    )

    churn_probability: Mapped[float] = mapped_column(
        Float, nullable=False
    )

    risk_level: Mapped[str] = mapped_column(
        Enum("Low", "Medium", "High", name="risk_level"),
        nullable=False,
    )

    model_version: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    predicted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
