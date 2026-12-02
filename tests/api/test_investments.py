import csv
from pathlib import Path

import pytest
import requests

CSV_PATH = (
    Path(__file__).resolve().parent.parent / "data"
    / "dados_investimentos.csv"
)


def carregar_dados_investimentos_csv():
    """Lê o CSV e devolve uma lista de casos de teste (DDT)."""
    casos = []
    with open(CSV_PATH, newline="", encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            casos.append(
                pytest.param(
                    linha["asset_name"],
                    float(linha["amount"]),
                    float(linha["purchase_price"]),
                    int(linha["days_invested"]),
                    int(linha["planned_days"]),
                    int(linha["status_esperado"]),
                    id=f"{linha['asset_name']}-{linha['amount']}",
                )
            )
    return casos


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


@pytest.mark.parametrize(
    "asset_name, amount, purchase_price, days_invested, planned_days, "
    "status_esperado",
    carregar_dados_investimentos_csv(),
)
def test_criar_investimento_ddt(
    base_url,
    auth_headers,
    asset_name,
    amount,
    purchase_price,
    days_invested,
    planned_days,
    status_esperado,
):
    """DDT: cria investimentos a partir do CSV e confere o status."""
    payload = {
        "asset_name": asset_name,
        "amount": amount,
        "purchase_price": purchase_price,
        "days_invested": days_invested,
        "planned_days": planned_days,
    }
    response = requests.post(
        f"{base_url}/api/investments",
        json=payload,
        headers=auth_headers,
    )
    try:
        assert response.status_code == status_esperado
    finally:
        if response.status_code == 201:
            novo_id = response.json()["id"]
            requests.delete(
                f"{base_url}/api/investments/{novo_id}",
                headers=auth_headers,
            )
