import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    """Testa health check da API."""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_get_gex_endpoint(client, sample_gex_data):
    """Testa endpoint de GEX."""
    response = await client.get(
        f"/api/v1/gex/{sample_gex_data['symbol']}",
        params={"underlying_price": float(sample_gex_data["underlying_price"])},
    )

    assert response.status_code == 200
    data = response.json()

    assert data["symbol"] == sample_gex_data["symbol"]
    assert "net_gex_total" in data
    assert "gamma_regime" in data
    assert "levels" in data
    assert "strikes" in data


@pytest.mark.asyncio
async def test_gex_response_structure(client):
    """Testa estrutura da resposta GEX."""
    response = await client.get("/api/v1/gex/SPY", params={"underlying_price": 520.50})

    assert response.status_code == 200
    data = response.json()

    required_fields = [
        "symbol",
        "underlying_price",
        "timestamp",
        "strikes",
        "levels",
        "net_gex_total",
        "gamma_regime",
        "regime_interpretation",
    ]

    for field in required_fields:
        assert field in data, f"Campo {field} ausente na resposta"
