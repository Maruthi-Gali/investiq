from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


ALLOWED_PERIOD_TYPES = {
    "QUARTERLY",
    "ANNUAL",
    "TTM",
}

ALLOWED_METRIC_UNITS = {
    "CURRENCY",
    "CURRENCY_PER_SHARE",
    "PERCENT",
    "RATIO",
    "SHARES",
    "COUNT",
}


class FinancialMetricCreate(BaseModel):
    company_id: UUID

    metric_name: str = Field(
        min_length=1,
        max_length=100,
    )

    metric_value: Decimal

    metric_unit: str = Field(
        min_length=1,
        max_length=30,
    )

    period_type: str

    period_end_date: date

    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
    )

    data_source_id: UUID | None = None

    @field_validator("metric_name", "metric_unit", "period_type")
    @classmethod
    def normalize_text(cls, value: str) -> str:
        return value.strip().upper()

    @field_validator("period_type")
    @classmethod
    def validate_period_type(cls, value: str) -> str:
        if value not in ALLOWED_PERIOD_TYPES:
            raise ValueError(
                "period_type must be QUARTERLY, ANNUAL, or TTM."
            )
        return value

    @field_validator("metric_unit")
    @classmethod
    def validate_metric_unit(cls, value: str) -> str:
        if value not in ALLOWED_METRIC_UNITS:
            raise ValueError(
                f"metric_unit must be one of {sorted(ALLOWED_METRIC_UNITS)}."
            )
        return value

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip().upper()

        if not value.isalpha():
            raise ValueError("currency must contain three letters.")

        return value


class FinancialMetricUpdate(BaseModel):
    metric_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
    )

    metric_value: Decimal | None = None

    metric_unit: str | None = Field(
        default=None,
        min_length=1,
        max_length=30,
    )

    period_type: str | None = None

    period_end_date: date | None = None

    currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
    )

    data_source_id: UUID | None = None

    @field_validator("metric_name", "metric_unit", "period_type")
    @classmethod
    def normalize_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return value.strip().upper()

    @field_validator("period_type")
    @classmethod
    def validate_period_type(cls, value: str | None) -> str | None:
        if value is not None and value not in ALLOWED_PERIOD_TYPES:
            raise ValueError(
                "period_type must be QUARTERLY, ANNUAL, or TTM."
            )
        return value

    @field_validator("metric_unit")
    @classmethod
    def validate_metric_unit(cls, value: str | None) -> str | None:
        if value is not None and value not in ALLOWED_METRIC_UNITS:
            raise ValueError(
                f"metric_unit must be one of {sorted(ALLOWED_METRIC_UNITS)}."
            )
        return value

    @field_validator("currency")
    @classmethod
    def normalize_currency(cls, value: str | None) -> str | None:
        if value is None:
            return None

        value = value.strip().upper()

        if not value.isalpha():
            raise ValueError("currency must contain three letters.")

        return value


class FinancialMetricResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    metric_name: str
    metric_value: Decimal
    metric_unit: str
    period_type: str
    period_end_date: date
    currency: str | None
    data_source_id: UUID | None
    created_at: datetime
    updated_at: datetime