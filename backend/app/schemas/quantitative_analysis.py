from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class DailyReturnResponse(BaseModel):
    trading_date: date
    closing_price: Decimal
    daily_return: Decimal | None


class QuantitativeAnalysisResponse(BaseModel):
    market_symbol_id: UUID

    start_date: date | None
    end_date: date | None

    total_trading_days: int

    daily_returns: list[DailyReturnResponse]

    cumulative_return: Decimal | None
    annualized_volatility: Decimal | None

    moving_average: Decimal | None
    moving_average_window: int

    week_52_high: Decimal | None
    week_52_low: Decimal | None

    average_volume: Decimal | None
    average_volume_window: int

    maximum_drawdown: Decimal | None