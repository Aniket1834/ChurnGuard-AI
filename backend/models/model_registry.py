
from datetime import datetime

from sqlalchemy import (
    Integer,
    String,
    Float,
    DateTime,
    Boolean,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.base import Base


class ModelRegistry(Base):
    __tablename__ = "model_registry"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, index=True
    )

    model_name: Mapped[str] = mapped_column(
        String(150), nullable=False
    )

    model_version: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False
    )

    algorithm: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    accuracy: Mapped[float | None] = mapped_column(Float)
    precision: Mapped[float | None] = mapped_column(Float)
    recall: Mapped[float | None] = mapped_column(Float)
    f1_score: Mapped[float | None] = mapped_column(Float)
    roc_auc: Mapped[float | None] = mapped_column(Float)

    artifact_path: Mapped[str | None] = mapped_column(
        String(500)
    )

    is_production: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    training_notes: Mapped[str | None] = mapped_column(Text)

    trained_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
