def test_discover_us_stock(client):
    response = client.get(
        "/api/v1/stock-discovery/search",
        params={
            "market": "US",
            "query": "NVDA",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["symbol"] == "NVDA"
    assert data[0]["company_name"] == "NVIDIA Corporation"
    assert data[0]["market"] == "US"


def test_discover_indian_stock(client):
    response = client.get(
        "/api/v1/stock-discovery/search",
        params={
            "market": "INDIA",
            "query": "RELIANCE",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["symbol"] == "RELIANCE"
    assert data[0]["market"] == "INDIA"


def test_unknown_stock_returns_empty_list(client):
    response = client.get(
        "/api/v1/stock-discovery/search",
        params={
            "market": "US",
            "query": "UNKNOWN",
        },
    )

    assert response.status_code == 200
    assert response.json() == []


def test_unsupported_market_returns_422(client):
    response = client.get(
        "/api/v1/stock-discovery/search",
        params={
            "market": "UK",
            "query": "NVDA",
        },
    )

    assert response.status_code == 422


def test_empty_query_returns_422(client):
    response = client.get(
        "/api/v1/stock-discovery/search",
        params={
            "market": "US",
            "query": "",
        },
    )

    assert response.status_code == 422


def test_repeated_discovery_does_not_duplicate_stock(client):
    params = {
        "market": "US",
        "query": "NVDA",
    }

    first_response = client.get(
        "/api/v1/stock-discovery/search",
        params=params,
    )

    second_response = client.get(
        "/api/v1/stock-discovery/search",
        params=params,
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert (
        first_response.json()[0]["id"]
        == second_response.json()[0]["id"]
    )