import requests


def test_criar_investimento(base_url, auth_headers):
    """Testa a criação de um novo investimento."""

    payload = {
        "asset_name": "CDB",
        "amount": 1000.00,
        "purchase_price": 100.00,
        "days_invested": 30,
        "planned_days": 365
    }

    response = requests.post(
        f"{base_url}/api/investments",
        json=payload,
        headers=auth_headers
    )

    assert response.status_code == 201

    data = response.json()

    assert "id" in data
    assert data["asset_name"] == "CDB"
    assert data["amount"] == 1000.00


def test_listar_investimentos(base_url, auth_headers):
    """Testa a listagem dos investimentos cadastrados."""

    response = requests.get(
        f"{base_url}/api/investments",
        headers=auth_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) > 0


def test_excluir_investimento(base_url, auth_headers):
    """Testa a exclusão de um investimento."""

    payload = {
        "asset_name": "CDB",
        "amount": 500.00,
        "purchase_price": 100.00,
        "days_invested": 10,
        "planned_days": 365
    }

    criacao = requests.post(
        f"{base_url}/api/investments",
        json=payload,
        headers=auth_headers
    )

    assert criacao.status_code == 201

    investment_id = criacao.json()["id"]

    exclusao = requests.delete(
        f"{base_url}/api/investments/{investment_id}",
        headers=auth_headers
    )

    assert exclusao.status_code == 200

    consulta = requests.get(
        f"{base_url}/api/investments",
        headers=auth_headers
    )

    assert consulta.status_code == 200

    ids = [item["id"] for item in consulta.json()]

    assert investment_id not in ids
