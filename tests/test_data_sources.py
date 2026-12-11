import uuid


def test_create_data_source(client):
    payload = {
        "name": "Test Market Data Provider",
        "provider_type": "MARKET_DATA",
        "base_url": "https://example.com/api",
        "market": "US",
        "is_active": True,
    }

    response = client.post(
        "/api/v1/data-sources/",
        json=payload,
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == payload["name"]
    assert data["provider_type"] == "MARKET_DATA"
    assert data["market"] == "US"
    assert data["is_active"] is True
    assert "id" in data


def test_get_data_sources(client):
    payload = {
        "name": "Test News Provider",
        "provider_type": "NEWS",
        "base_url": "https://example.com/news",
        "market": "GLOBAL",
    }

    client.post("/api/v1/data-sources/", json=payload)

    response = client.get("/api/v1/data-sources/")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["name"] == "Test News Provider"


def test_get_data_source_by_id(client):
    payload = {
        "name": "Test Regulatory Provider",
        "provider_type": "REGULATORY",
        "market": "INDIA",
    }

    create_response = client.post(
        "/api/v1/data-sources/",
        json=payload,
    )

    data_source_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/data-sources/{data_source_id}"
    )

    assert response.status_code == 200
    assert response.json()["name"] == payload["name"]


def test_get_data_source_not_found(client):
    nonexistent_id = str(uuid.uuid4())

    response = client.get(
        f"/api/v1/data-sources/{nonexistent_id}"
    )

    assert response.status_code == 404

    data = response.json()

    assert data["success"] is False
    assert data["error"]["code"] == "HTTP_404"


def test_update_data_source(client):
    payload = {
        "name": "Original Data Provider",
        "provider_type": "MARKET_DATA",
        "market": "US",
    }

    create_response = client.post(
        "/api/v1/data-sources/",
        json=payload,
    )

    data_source_id = create_response.json()["id"]

    update_payload = {
        "name": "Updated Data Provider",
        "is_active": False,
    }

    response = client.put(
        f"/api/v1/data-sources/{data_source_id}",
        json=update_payload,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Updated Data Provider"
    assert data["is_active"] is False
    assert data["provider_type"] == "MARKET_DATA"


def test_delete_data_source(client):
    payload = {
        "name": "Delete Test Provider",
        "provider_type": "NEWS",
        "market": "GLOBAL",
    }

    create_response = client.post(
        "/api/v1/data-sources/",
        json=payload,
    )

    data_source_id = create_response.json()["id"]

    response = client.delete(
        f"/api/v1/data-sources/{data_source_id}"
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/v1/data-sources/{data_source_id}"
    )

    assert get_response.status_code == 404


def test_create_duplicate_data_source_returns_409(client):
    payload = {
        "name": "Duplicate Provider",
        "provider_type": "MARKET_DATA",
        "market": "US",
    }

    first_response = client.post(
        "/api/v1/data-sources/",
        json=payload,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/v1/data-sources/",
        json=payload,
    )

    assert second_response.status_code == 409


def test_create_data_source_with_invalid_provider_type_returns_422(client):
    payload = {
        "name": "Invalid Provider",
        "provider_type": "INVALID_TYPE",
        "market": "US",
    }

    response = client.post(
        "/api/v1/data-sources/",
        json=payload,
    )

    assert response.status_code == 422


def test_create_data_source_with_invalid_market_returns_422(client):
    payload = {
        "name": "Invalid Market Provider",
        "provider_type": "MARKET_DATA",
        "market": "EUROPE",
    }

    response = client.post(
        "/api/v1/data-sources/",
        json=payload,
    )

    assert response.status_code == 422