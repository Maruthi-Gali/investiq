from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from backend.app.models import Company, FinancialMetric
from backend.app.schemas import (
    FinancialMetricCreate,
    FinancialMetricUpdate,
)
from backend.app.services.financial_metric import (
    create_financial_metric,
    get_financial_metric,
    get_financial_metrics,
    update_financial_metric,
    delete_financial_metric,
)


def create_test_company(db_session):
    company = Company(
        name="Test Financial Company",
        country_code="US",
        sector="Technology",
        industry="Software",
        website="https://example.com",
    )

    db_session.add(company)
    db_session.flush()

    return company


def create_metric_schema(company_id, **overrides):
    data = {
        "company_id": company_id,
        "metric_name": "REVENUE",
        "metric_value": Decimal("1500000.50"),
        "metric_unit": "CURRENCY",
        "period_type": "QUARTERLY",
        "period_end_date": date(2026, 9, 30),
        "currency": "USD",
        "data_source_id": None,
    }

    data.update(overrides)

    return FinancialMetricCreate(**data)


def test_create_financial_metric(db_session):
    company = create_test_company(db_session)

    metric_data = create_metric_schema(company.id)

    metric = create_financial_metric(
        db_session,
        metric_data,
    )

    assert metric.id is not None
    assert metric.company_id == company.id
    assert metric.metric_name == "REVENUE"
    assert metric.metric_value == Decimal("1500000.50")
    assert metric.period_type == "QUARTERLY"


def test_get_financial_metric(db_session):
    company = create_test_company(db_session)

    metric = create_financial_metric(
        db_session,
        create_metric_schema(company.id),
    )

    result = get_financial_metric(
        db_session,
        metric.id,
    )

    assert result is not None
    assert result.id == metric.id


def test_get_nonexistent_financial_metric(db_session):
    import uuid

    result = get_financial_metric(
        db_session,
        uuid.uuid4(),
    )

    assert result is None


def test_get_financial_metrics(db_session):
    company = create_test_company(db_session)

    create_financial_metric(
        db_session,
        create_metric_schema(company.id),
    )

    metrics = get_financial_metrics(db_session)

    assert len(metrics) == 1
    assert metrics[0].metric_name == "REVENUE"


def test_filter_financial_metrics(db_session):
    company = create_test_company(db_session)

    create_financial_metric(
        db_session,
        create_metric_schema(company.id),
    )

    results = get_financial_metrics(
        db_session,
        company_id=company.id,
        metric_name="REVENUE",
        period_type="QUARTERLY",
    )

    assert len(results) == 1
    assert results[0].company_id == company.id


def test_update_financial_metric(db_session):
    company = create_test_company(db_session)

    metric = create_financial_metric(
        db_session,
        create_metric_schema(company.id),
    )

    update_data = FinancialMetricUpdate(
        metric_value=Decimal("2000000.75"),
    )

    updated_metric = update_financial_metric(
        db_session,
        metric,
        update_data,
    )

    assert updated_metric.metric_value == Decimal("2000000.75")
    assert updated_metric.metric_name == "REVENUE"


def test_invalid_financial_metric_update(db_session):
    company = create_test_company(db_session)

    metric = create_financial_metric(
        db_session,
        create_metric_schema(company.id),
    )

    update_data = FinancialMetricUpdate(
        metric_name=None,
    )

    with pytest.raises(ValueError):
        update_financial_metric(
            db_session,
            metric,
            update_data,
        )

def test_delete_financial_metric(db_session):
    company = create_test_company(db_session)

    metric = create_financial_metric(
        db_session,
        create_metric_schema(company.id),
    )

    metric_id = metric.id

    delete_financial_metric(
        db_session,
        metric,
    )

    result = get_financial_metric(
        db_session,
        metric_id,
    )

    assert result is None


def test_duplicate_financial_metric(db_session):
    company = create_test_company(db_session)

    metric_data = create_metric_schema(company.id)

    create_financial_metric(
        db_session,
        metric_data,
    )

    with pytest.raises(IntegrityError):
        create_financial_metric(
            db_session,
            metric_data,
        )


def test_create_negative_financial_metric(db_session):
    company = create_test_company(db_session)

    metric_data = create_metric_schema(
        company.id,
        metric_name="NET_INCOME",
        metric_value=Decimal("-250000.50"),
    )

    metric = create_financial_metric(
        db_session,
        metric_data,
    )

    assert metric.metric_value == Decimal("-250000.50")