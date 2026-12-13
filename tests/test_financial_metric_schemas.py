import pytest
from pydantic import ValidationError

from backend.app.schemas.financial_metric import (
    FinancialMetricCreate,
    FinancialMetricUpdate,
)


def create_metric(**overrides):
    data = {
        "company_id": "a7b8ce1f-8d8c-4dd5-b37b-159e081473c1",
        "metric_name": "REVENUE",
        "metric_value": "1500000.50",
        "metric_unit": "CURRENCY",
        "period_type": "QUARTERLY",
        "period_end_date": "2026-09-30",
        "currency": "INR",
        "data_source_id": None,
    }

    data.update(overrides)
    return data


def test_valid_financial_metric():
    metric = FinancialMetricCreate(**create_metric())

    assert metric.metric_name == "REVENUE"
    assert metric.metric_value == 1500000.50
    assert metric.period_type == "QUARTERLY"
    assert metric.currency == "INR"


def test_metric_fields_are_normalized():
    metric = FinancialMetricCreate(
        **create_metric(
            metric_name=" revenue ",
            metric_unit="currency",
            period_type="quarterly",
            currency="inr",
        )
    )

    assert metric.metric_name == "REVENUE"
    assert metric.metric_unit == "CURRENCY"
    assert metric.period_type == "QUARTERLY"
    assert metric.currency == "INR"


def test_negative_metric_value_is_allowed():
    metric = FinancialMetricCreate(
        **create_metric(metric_value="-250000.50")
    )

    assert metric.metric_value == -250000.50


def test_unsupported_period_type_is_rejected():
    with pytest.raises(ValidationError):
        FinancialMetricCreate(
            **create_metric(period_type="MONTHLY")
        )


def test_unsupported_metric_unit_is_rejected():
    with pytest.raises(ValidationError):
        FinancialMetricCreate(
            **create_metric(metric_unit="INVALID")
        )


def test_invalid_currency_is_rejected():
    with pytest.raises(ValidationError):
        FinancialMetricCreate(
            **create_metric(currency="12A")
        )


def test_missing_currency_is_allowed():
    metric = FinancialMetricCreate(
        **create_metric(currency=None)
    )

    assert metric.currency is None


def test_partial_metric_update():
    update = FinancialMetricUpdate(
        metric_value="2000000.75"
    )

    assert update.metric_value == 2000000.75
    assert update.metric_name is None
    assert update.period_type is None


def test_invalid_period_type_in_update_is_rejected():
    with pytest.raises(ValidationError):
        FinancialMetricUpdate(period_type="MONTHLY")


def test_invalid_metric_unit_in_update_is_rejected():
    with pytest.raises(ValidationError):
        FinancialMetricUpdate(metric_unit="INVALID")


def test_currency_normalization_in_update():
    update = FinancialMetricUpdate(currency="usd")

    assert update.currency == "USD"