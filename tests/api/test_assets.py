import requests


def test_listar_ativos_publicos(base_url):
    """Valida a consulta à tabela
     pública de taxas de ativos sem autenticação."""

    response = requests.get(f"{base_url}/api/assets")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) > 0


def test_atualizar_taxa_ativo(base_url, auth_headers):
    """Testa a atualização da taxa anual de um ativo."""

    payload = {
        "asset_name": "ATIVO_TESTE_PYTEST",
        "annual_rate": 7.5
    }

    response = requests.put(
        f"{base_url}/api/assets",
        json=payload,
        headers=auth_headers
    )

    assert response.status_code == 200

    consulta = requests.get(f"{base_url}/api/assets")
    ativos = consulta.json()

    ativo = next(
        (
            item for item in ativos
            if item["asset_name"] == "ATIVO_TESTE_PYTEST"
        ),
        None
    )

    assert ativo is not None
    assert ativo["annual_rate"] == 7.5
