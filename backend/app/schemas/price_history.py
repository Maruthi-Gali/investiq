from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


class PriceHistoryCreate(BaseModel):
    market_symbol_id: UUID

    trading_date: date

    open_price: Decimal = Field(ge=0)
    high_price: Decimal = Field(ge=0)
    low_price: Decimal = Field(ge=0)
    close_price: Decimal = Field(ge=0)

    adjusted_close: Decimal | None = Field(
        default=None,
        ge=0,
    )

    volume: int = Field(ge=0)

    data_source_id: UUID | None = None

    @model_validator(mode="after")
    def validate_price_range(self):
        if self.high_price < self.low_price:
            raise ValueError(
                "high_price cannot be lower than low_price."
            )

        if not (
            self.low_price <= self.open_price <= self.high_price
        ):
            raise ValueError(
                "open_price must be between low_price and high_price."
            )

        if not (
            self.low_price <= self.close_price <= self.high_price
        ):
            raise ValueError(
                "close_price must be between low_price and high_price."
            )

        return self


class PriceHistoryUpdate(BaseModel):
    trading_date: date | None = None

    open_price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    high_price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    low_price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    close_price: Decimal | None = Field(
        default=None,
        ge=0,
    )

    adjusted_close: Decimal | None = Field(
        default=None,
        ge=0,
    )

    volume: int | None = Field(
        default=None,
        ge=0,
    )

    data_source_id: UUID | None = None

    @model_validator(mode="after")
    def validate_price_range(self):
        if (
            self.high_price is not None
            and self.low_price is not None
            and self.high_price < self.low_price
        ):
            raise ValueError(
                "high_price cannot be lower than low_price."
            )

        if (
            self.open_price is not None
            and self.high_price is not None
            and self.low_price is not None
            and not (
                self.low_price
                <= self.open_price
                <= self.high_price
            )
        ):
            raise ValueError(
                "open_price must be between low_price and high_price."
            )

        if (
            self.close_price is not None
            and self.high_price is not None
            and self.low_price is not None
            and not (
                self.low_price
                <= self.close_price
                <= self.high_price
            )
        ):
            raise ValueError(
                "close_price must be between low_price and high_price."
            )

        return self


class PriceHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    market_symbol_id: UUID
    trading_date: date

    open_price: Decimal
    high_price: Decimal
    low_price: Decimal
    close_price: Decimal

    adjusted_close: Decimal | None

    volume: int

    data_source_id: UUID | None

    created_at: datetime
    updated_at: datetime