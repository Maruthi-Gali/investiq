from datetime import datetime
import uuid

from sqlalchemy import (
    Boolean,
    DateTime,
    String,
    Uuid,
    func,
)

from backend.app.core.database import Base

from sqlalchemy.orm import Mapped, mapped_column, relationship


class DataSource(Base):
    __tablename__ = "data_sources"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid.uuid4,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        unique=True,
        index=True,
    )

    provider_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    base_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    market: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    price_history = relationship(
    "PriceHistory",
    back_populates="data_source",
    )

    financial_metrics = relationship(
    "FinancialMetric",
    back_populates="data_source",
    )

    documents = relationship(
    "Document",
    back_populates="data_source",
    )