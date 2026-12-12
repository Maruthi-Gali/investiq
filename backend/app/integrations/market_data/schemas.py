from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class NormalizedPriceData(BaseModel):
    """
    Standardized historical market price data.

    This schema provides a common structure for financial
    data received from different market-data providers.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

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

    @model_validator(mode="after")
    def validate_price_range(self):
        if self.high_price < self.low_price:
            raise ValueError(
                "high_price cannot be lower than low_price."
            )

        if not (
            self.low_price
            <= self.open_price
            <= self.high_price
        ):
            raise ValueError(
                "open_price must be between low_price and high_price."
            )

        if not (
            self.low_price
            <= self.close_price
            <= self.high_price
        ):
            raise ValueError(
                "close_price must be between low_price and high_price."
            )

        return self