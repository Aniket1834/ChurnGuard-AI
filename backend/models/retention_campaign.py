
from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Numeric,
    Enum,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.base import Base


class RetentionCampaign(Base):
    __tablename__ = "retention_campaigns"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id"), nullable=False, index=True
    )

    campaign_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    campaign_type: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    offer_details: Mapped[str | None] = mapped_column(Text)

    discount_amount: Mapped[float | None] = mapped_column(
        Numeric(10, 2)
    )

    status: Mapped[str] = mapped_column(
        Enum(
            "planned",
            "active",
            "completed",
            "cancelled",
            name="campaign_status",
        ),
        default="planned",
        nullable=False,
    )

    outcome: Mapped[str | None] = mapped_column(
        String(100)
    )

    assigned_to: Mapped[int | None] = mapped_column(
        ForeignKey("users.id")
    )

    start_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    end_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
