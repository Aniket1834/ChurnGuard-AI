
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String,
    Integer,
    Numeric,
    DateTime,
    Boolean,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.base import Base


class Customer(Base):
    __tablename__ = "customers"

    # Primary Key
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    # Customer Information
    customer_id: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )

    gender: Mapped[str | None] = mapped_column(String(20))

    senior_citizen: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    partner: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    dependents: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    # Subscription Information
    tenure: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    phone_service: Mapped[bool | None] = mapped_column(Boolean)

    multiple_lines: Mapped[str | None] = mapped_column(String(50))

    internet_service: Mapped[str | None] = mapped_column(String(50))

    online_security: Mapped[str | None] = mapped_column(String(50))

    online_backup: Mapped[str | None] = mapped_column(String(50))

    device_protection: Mapped[str | None] = mapped_column(String(50))

    tech_support: Mapped[str | None] = mapped_column(String(50))

    streaming_tv: Mapped[str | None] = mapped_column(String(50))

    streaming_movies: Mapped[str | None] = mapped_column(String(50))

    # Contract and Billing Information
    contract: Mapped[str | None] = mapped_column(String(50))

    paperless_billing: Mapped[bool | None] = mapped_column(Boolean)

    payment_method: Mapped[str | None] = mapped_column(String(100))

    monthly_charges: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2)
    )

    total_charges: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2)
    )

    # Churn Information
    churn: Mapped[bool | None] = mapped_column(Boolean)

    # Application Management
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
