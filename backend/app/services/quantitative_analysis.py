import numpy as np

from decimal import Decimal

from sqlalchemy.orm import Session

from backend.app.models import PriceHistory


def get_historical_prices(
    db: Session,
    market_symbol_id,
    start_date=None,
    end_date=None,
) -> list[PriceHistory]:
    query = db.query(PriceHistory).filter(
        PriceHistory.market_symbol_id == market_symbol_id
    )

    if start_date is not None:
        query = query.filter(
            PriceHistory.trading_date >= start_date
        )

    if end_date is not None:
        query = query.filter(
            PriceHistory.trading_date <= end_date
        )

    return (
        query
        .order_by(PriceHistory.trading_date.asc())
        .all()
    )


def calculate_daily_returns(
    prices: list[PriceHistory],
) -> list[dict]:
    results = []

    previous_price = None

    for price in prices:
        current_price = (
            price.adjusted_close
            if price.adjusted_close is not None
            else price.close_price
        )

        if previous_price is None:
            daily_return = None
        else:
            if previous_price <= 0:
                raise ValueError(
                    "Previous closing price must be greater than zero."
                )

            daily_return = (
                (current_price - previous_price)
                / previous_price
            ) * Decimal("100")

        results.append({
            "trading_date": price.trading_date,
            "closing_price": current_price,
            "daily_return": daily_return,
        })

        previous_price = current_price

    return results


def calculate_cumulative_return(
    prices: list[PriceHistory],
) -> Decimal | None:
    if len(prices) < 2:
        return None

    first_price = (
        prices[0].adjusted_close
        if prices[0].adjusted_close is not None
        else prices[0].close_price
    )

    last_price = (
        prices[-1].adjusted_close
        if prices[-1].adjusted_close is not None
        else prices[-1].close_price
    )

    if first_price <= 0:
        raise ValueError(
            "Initial price must be greater than zero."
        )

    return (
        (last_price - first_price) / first_price
    ) * Decimal("100")


def calculate_annualized_volatility(
    prices: list[PriceHistory],
) -> Decimal | None:
    if len(prices) < 3:
        return None

    daily_returns = calculate_daily_returns(prices)

    returns = [
        float(result["daily_return"])
        for result in daily_returns
        if result["daily_return"] is not None
    ]

    if len(returns) < 2:
        return None

    daily_volatility = np.std(returns, ddof=1)

    annualized_volatility = (
        daily_volatility * np.sqrt(252)
    )

    return Decimal(str(annualized_volatility * 100))


def calculate_moving_average(
    prices: list[PriceHistory],
    window: int = 20,
) -> Decimal | None:
    if window <= 0:
        raise ValueError("Moving average window must be positive.")

    if len(prices) < window:
        return None

    closing_prices = [
        price.adjusted_close
        if price.adjusted_close is not None
        else price.close_price
        for price in prices[-window:]
    ]

    return sum(closing_prices) / Decimal(window)



def calculate_52_week_high(
    prices: list[PriceHistory],
) -> Decimal | None:
    if not prices:
        return None

    closing_prices = [
        price.adjusted_close
        if price.adjusted_close is not None
        else price.close_price
        for price in prices
    ]

    return max(closing_prices)


def calculate_52_week_low(
    prices: list[PriceHistory],
) -> Decimal | None:
    if not prices:
        return None

    closing_prices = [
        price.adjusted_close
        if price.adjusted_close is not None
        else price.close_price
        for price in prices
    ]

    return min(closing_prices)


def calculate_average_volume(
    prices: list[PriceHistory],
    window: int = 20,
) -> Decimal | None:
    if window <= 0:
        raise ValueError("Average volume window must be positive.")

    if len(prices) < window:
        return None

    volumes = [
        Decimal(price.volume)
        for price in prices[-window:]
    ]

    return sum(volumes) / Decimal(window)


def calculate_max_drawdown(
    prices: list[PriceHistory],
) -> Decimal | None:
    if len(prices) < 2:
        return None

    closing_prices = [
        price.adjusted_close
        if price.adjusted_close is not None
        else price.close_price
        for price in prices
    ]

    peak_price = closing_prices[0]
    max_drawdown = Decimal("0")

    for current_price in closing_prices:
        if current_price > peak_price:
            peak_price = current_price

        if peak_price <= 0:
            raise ValueError("Peak price must be greater than zero.")

        drawdown = (
            (peak_price - current_price) / peak_price
        ) * Decimal("100")

        max_drawdown = max(max_drawdown, drawdown)

    return max_drawdown