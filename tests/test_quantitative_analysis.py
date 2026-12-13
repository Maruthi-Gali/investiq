import pytest
from datetime import date
from decimal import Decimal
from types import SimpleNamespace


from backend.app.services.quantitative_analysis import (
    calculate_daily_returns,
    calculate_cumulative_return,
    calculate_annualized_volatility,
    calculate_moving_average,
    calculate_52_week_high,
    calculate_52_week_low,
    calculate_average_volume,
    calculate_max_drawdown
)

def create_price(
    trading_date,
    close_price,
    adjusted_close=None,
    volume=0,
):
    return SimpleNamespace(
        trading_date=trading_date,
        close_price=Decimal(str(close_price)),
        adjusted_close=(
            Decimal(str(adjusted_close))
            if adjusted_close is not None
            else None
        ),
        volume=volume,
    )

def test_calculate_daily_returns():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "105"),
        create_price(date(2026, 12, 3), "110"),
        create_price(date(2026, 12, 4), "108"),
    ]

    results = calculate_daily_returns(prices)

    assert len(results) == 4
    assert results[0]["daily_return"] is None

    assert results[1]["daily_return"] == Decimal("5.00")

    assert results[2]["daily_return"] == (
        Decimal("110") - Decimal("105")
    ) / Decimal("105") * Decimal("100")

    assert results[3]["daily_return"] == (
        Decimal("108") - Decimal("110")
    ) / Decimal("110") * Decimal("100")


def test_calculate_daily_returns_uses_adjusted_close():
    prices = [
        create_price(
            date(2026, 12, 1),
            "100",
            "100",
        ),
        create_price(
            date(2026, 12, 2),
            "110",
            "105",
        ),
    ]

    results = calculate_daily_returns(prices)

    assert results[1]["closing_price"] == Decimal("105")
    assert results[1]["daily_return"] == Decimal("5")


def test_calculate_cumulative_return():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "105"),
        create_price(date(2026, 12, 3), "110"),
    ]

    result = calculate_cumulative_return(prices)

    assert result == Decimal("10")


def test_calculate_negative_cumulative_return():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "90"),
    ]

    result = calculate_cumulative_return(prices)

    assert result == Decimal("-10")


def test_cumulative_return_with_insufficient_data():
    prices = [
        create_price(date(2026, 12, 1), "100"),
    ]

    result = calculate_cumulative_return(prices)

    assert result is None


def test_cumulative_return_with_adjusted_close():
    prices = [
        create_price(
            date(2026, 12, 1),
            "100",
            "100",
        ),
        create_price(
            date(2026, 12, 2),
            "120",
            "110",
        ),
    ]

    result = calculate_cumulative_return(prices)

    assert result == Decimal("10")


def test_calculate_annualized_volatility():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "110"),
        create_price(date(2026, 12, 3), "99"),
    ]

    result = calculate_annualized_volatility(prices)

    assert result is not None
    assert result > 0


def test_annualized_volatility_with_insufficient_data():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "110"),
    ]

    result = calculate_annualized_volatility(prices)

    assert result is None


def test_annualized_volatility_with_zero_volatility():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "100"),
        create_price(date(2026, 12, 3), "100"),
    ]

    result = calculate_annualized_volatility(prices)

    assert result == Decimal("0.0")


def test_calculate_moving_average():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "110"),
        create_price(date(2026, 12, 3), "120"),
    ]

    result = calculate_moving_average(prices, window=3)

    assert result == Decimal("110")


def test_moving_average_with_insufficient_data():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "110"),
    ]

    result = calculate_moving_average(prices, window=3)

    assert result is None


def test_moving_average_uses_adjusted_close():
    prices = [
        create_price(date(2026, 12, 1), "100", "90"),
        create_price(date(2026, 12, 2), "110", "100"),
        create_price(date(2026, 12, 3), "120", "110"),
    ]

    result = calculate_moving_average(prices, window=3)

    assert result == Decimal("100")


def test_calculate_52_week_high():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "150"),
        create_price(date(2026, 12, 3), "120"),
    ]

    assert calculate_52_week_high(prices) == Decimal("150")


def test_calculate_52_week_low():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "150"),
        create_price(date(2026, 12, 3), "80"),
    ]

    assert calculate_52_week_low(prices) == Decimal("80")


def test_52_week_high_and_low_with_empty_prices():
    assert calculate_52_week_high([]) is None
    assert calculate_52_week_low([]) is None


def test_52_week_high_and_low_use_adjusted_close():
    prices = [
        create_price(date(2026, 12, 1), "100", "90"),
        create_price(date(2026, 12, 2), "150", "130"),
        create_price(date(2026, 12, 3), "120", "110"),
    ]

    assert calculate_52_week_high(prices) == Decimal("130")
    assert calculate_52_week_low(prices) == Decimal("90")


def test_calculate_average_volume():
    prices = [
        create_price(date(2026, 12, 1), "100", volume=100000),
        create_price(date(2026, 12, 2), "110", volume=150000),
        create_price(date(2026, 12, 3), "120", volume=200000),
    ]

    result = calculate_average_volume(prices, window=3)

    assert result == Decimal("150000")


def test_average_volume_with_insufficient_data():
    prices = [
        create_price(date(2026, 12, 1), "100", volume=100000),
        create_price(date(2026, 12, 2), "110", volume=150000),
    ]

    result = calculate_average_volume(prices, window=3)

    assert result is None


def test_average_volume_with_custom_window():
    prices = [
        create_price(date(2026, 12, 1), "100", volume=100000),
        create_price(date(2026, 12, 2), "110", volume=150000),
        create_price(date(2026, 12, 3), "120", volume=200000),
    ]

    result = calculate_average_volume(prices, window=2)

    assert result == Decimal("175000")


def test_average_volume_with_invalid_window():
    prices = [
        create_price(date(2026, 12, 1), "100", volume=100000),
    ]

    with pytest.raises(ValueError):
        calculate_average_volume(prices, window=0)


def test_calculate_max_drawdown():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "150"),
        create_price(date(2026, 12, 3), "120"),
        create_price(date(2026, 12, 4), "140"),
    ]

    result = calculate_max_drawdown(prices)

    assert result == Decimal("20.0")


def test_max_drawdown_with_no_decline():
    prices = [
        create_price(date(2026, 12, 1), "100"),
        create_price(date(2026, 12, 2), "110"),
        create_price(date(2026, 12, 3), "120"),
    ]

    result = calculate_max_drawdown(prices)

    assert result == Decimal("0")


def test_max_drawdown_with_insufficient_data():
    prices = [
        create_price(date(2026, 12, 1), "100"),
    ]

    assert calculate_max_drawdown(prices) is None


def test_max_drawdown_uses_adjusted_close():
    prices = [
        create_price(date(2026, 12, 1), "100", "100"),
        create_price(date(2026, 12, 2), "150", "120"),
        create_price(date(2026, 12, 3), "130", "90"),
    ]

    result = calculate_max_drawdown(prices)

    assert result == Decimal("25.0")

def test_daily_returns_reject_zero_previous_price():
    prices = [
        create_price(date(2026, 12, 1), "0"),
        create_price(date(2026, 12, 2), "100"),
    ]

    with pytest.raises(ValueError, match="Previous closing price"):
        calculate_daily_returns(prices)