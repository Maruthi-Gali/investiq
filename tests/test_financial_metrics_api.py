from decimal import Decimal

from backend.app.models import Company


def create_test_company(db_session):
    """Create a company for financial metric API tests."""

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


def create_metric_payload(company_id):
    return {
        "company_id": str(company_id),
        "metric_name": "REVENUE",
        "metric_value": 1500000.50,
        "metric_unit": "CURRENCY",
        "period_type": "QUARTERLY",
        "period_end_date": "2026-09-30",
        "currency": "USD",
    }


def test_create_financial_metric(client, db_session):
    company = create_test_company(db_session)

    response = client.post(
        "/api/v1/financial-metrics/",
        json=create_metric_payload(company.id),
    )

    assert response.status_code == 201

    data = response.json()

    assert data["company_id"] == str(company.id)
    assert data["metric_name"] == "REVENUE"
    assert Decimal(data["metric_value"]) == Decimal("1500000.50000000")
    assert data["metric_unit"] == "CURRENCY"
    assert data["period_type"] == "QUARTERLY"
    assert data["period_end_date"] == "2026-09-30"
    assert data["currency"] == "USD"


def test_get_financial_metrics(client, db_session):
    company = create_test_company(db_session)

    client.post(
        "/api/v1/financial-metrics/",
        json=create_metric_payload(company.id),
    )

    response = client.get("/api/v1/financial-metrics/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_financial_metric_by_id(client, db_session):
    company = create_test_company(db_session)

    create_response = client.post(
        "/api/v1/financial-metrics/",
        json=create_metric_payload(company.id),
    )

    financial_metric_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/financial-metrics/{financial_metric_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == financial_metric_id


def test_filter_financial_metrics(client, db_session):
    company = create_test_company(db_session)

    client.post(
        "/api/v1/financial-metrics/",
        json=create_metric_payload(company.id),
    )

    response = client.get(
        "/api/v1/financial-metrics/",
        params={
            "company_id": str(company.id),
            "metric_name": "REVENUE",
            "period_type": "QUARTERLY",
        },
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["metric_name"] == "REVENUE"


def test_update_financial_metric(client, db_session):
    company = create_test_company(db_session)

    create_response = client.post(
        "/api/v1/financial-metrics/",
        json=create_metric_payload(company.id),
    )

    financial_metric_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/financial-metrics/{financial_metric_id}",
        json={
            "metric_value": 1750000.75,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert Decimal(data["metric_value"]) == Decimal("1750000.75000000")


def test_invalid_financial_metric(client, db_session):
    company = create_test_company(db_session)

    payload = create_metric_payload(company.id)
    payload["period_type"] = "MONTHLY"

    response = client.post(
        "/api/v1/financial-metrics/",
        json=payload,
    )

    assert response.status_code == 422


def test_duplicate_financial_metric(client, db_session):
    company = create_test_company(db_session)
    payload = create_metric_payload(company.id)

    first_response = client.post(
        "/api/v1/financial-metrics/",
        json=payload,
    )

    second_response = client.post(
        "/api/v1/financial-metrics/",
        json=payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_delete_financial_metric(client, db_session):
    company = create_test_company(db_session)

    create_response = client.post(
        "/api/v1/financial-metrics/",
        json=create_metric_payload(company.id),
    )

    financial_metric_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/financial-metrics/{financial_metric_id}"
    )

    assert delete_response.status_code == 204

    get_response = client.get(
        f"/api/v1/financial-metrics/{financial_metric_id}"
    )

    assert get_response.status_code == 404


def test_get_nonexistent_financial_metric(client):
    response = client.get(
        "/api/v1/financial-metrics/"
        "00000000-0000-0000-0000-000000000001"
    )

    assert response.status_code == 404