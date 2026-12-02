import requests

URL_RETIRADA = "/api/simulate/tax-withdrawal"


def simular_retirada(base_url, auth_headers, valor):
    """Chama a simulação de retirada com imposto e devolve a resposta."""
    return requests.post(
        f"{base_url}{URL_RETIRADA}",
        json={"target_amount": valor},
        headers=auth_headers,
    )


def test_retirada_retorna_lista_de_ativos(base_url, auth_headers):
    """Retirada de 50000: status 200 e uma lista com os ativos."""
    response = simular_retirada(base_url, auth_headers, 50000)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0


def test_retirada_estrutura_dos_itens(base_url, auth_headers):
    """Cada item deve trazer todos os campos do imposto."""
    data = simular_retirada(base_url, auth_headers, 50000).json()
    campos = (
        "asset_name",
        "asset_type",
        "current_val",
        "tax_due",
        "effective_tax_rate",
        "net_amount",
        "is_exempt",
    )
    for item in data:
        for campo in campos:
            assert campo in item


def test_retirada_liquido_igual_alvo_menos_imposto(base_url, auth_headers):
    """Conta feita a mão: líquido = valor retirado - imposto."""
    alvo = 50000
    data = simular_retirada(base_url, auth_headers, alvo).json()
    for item in data:
        assert item["tax_due"] >= 0
        assert abs(item["net_amount"] - (alvo - item["tax_due"])) < 0.01


def test_retirada_zero_nao_cobra_imposto(base_url, auth_headers):
    """Retirar 0 não gera imposto nem valor líquido."""
    data = simular_retirada(base_url, auth_headers, 0).json()
    for item in data:
        assert item["tax_due"] == 0
        assert item["net_amount"] == 0


def test_retirada_maior_gera_mais_imposto(base_url, auth_headers):
    """Retirar mais dinheiro deve gerar mais imposto."""
    pequena = simular_retirada(base_url, auth_headers, 10000).json()
    grande = simular_retirada(base_url, auth_headers, 50000).json()
    assert grande[0]["tax_due"] > pequena[0]["tax_due"]
