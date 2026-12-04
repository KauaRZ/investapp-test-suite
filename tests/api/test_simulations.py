import requests

URL = "/api/simulate/yield-monthly"
URL_RETIRADA = "/api/simulate/tax-withdrawal"


def simular(base_url, auth_headers, meses):
    """Chama a simulação de rendimento mensal e devolve a resposta."""
    return requests.post(
        f"{base_url}{URL}", json={"months": meses}, headers=auth_headers
    )


def test_simular_rendimento_12_meses(base_url, auth_headers):
    """Valida a simulação para 12 meses: um bloco por mês."""
    response = simular(base_url, auth_headers, 12)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    meses = data["monthly_breakdown"]
    assert [m["month"] for m in meses] == list(range(1, 13))


def test_estrutura_da_resposta(base_url, auth_headers):
    """Valida os campos principais da resposta e de cada ativo."""
    data = simular(base_url, auth_headers, 12).json()
    for campo in (
        "monthly_breakdown",
        "type_summary",
        "total_portfolio_invested",
        "total_portfolio_future",
        "total_portfolio_profit",
        "total_portfolio_growth_pct",
    ):
        assert campo in data
    for mes in data["monthly_breakdown"]:
        assert "total_month_value" in mes
        for ativo in mes["assets"]:
            assert "asset_name" in ativo
            assert "asset_type" in ativo
            assert ativo["projected_value"] > 0
            assert "monthly_growth_pct" in ativo


def test_totais_sao_consistentes(base_url, auth_headers):
    """Lucro = futuro - investido; soma dos ativos = total do mês."""
    data = simular(base_url, auth_headers, 12).json()
    lucro = data["total_portfolio_future"] - data["total_portfolio_invested"]
    assert abs(data["total_portfolio_profit"] - lucro) < 0.05
    for mes in data["monthly_breakdown"]:
        soma = sum(a["projected_value"] for a in mes["assets"])
        assert abs(mes["total_month_value"] - soma) < 0.1


def test_mais_meses_projeta_valor_maior(base_url, auth_headers):
    """Prazo maior deve projetar um valor futuro maior."""
    curto = simular(base_url, auth_headers, 6).json()
    longo = simular(base_url, auth_headers, 12).json()
    assert longo["total_portfolio_future"] > curto["total_portfolio_future"]


def test_primeiro_mes_cresce_o_percentual_declarado(base_url, auth_headers):
    """No mês 1, o crescimento deve ser o monthly_growth_pct declarado."""
    data = simular(base_url, auth_headers, 12).json()
    meses = data["monthly_breakdown"]
    base = data["total_portfolio_invested"] / len(meses[0]["assets"])
    ativo = meses[0]["assets"][0]
    print("\nTOTAL INVESTIDO:", data["total_portfolio_invested"])
    print("QUANTIDADE DE ATIVOS:", len(meses[0]["assets"]))
    print("DADOS DO PRIMEIRO ATIVO:", ativo)
    print("DADOS DE TODOS OS ATIVOS:", meses[0]["assets"])
    crescimento = (ativo["projected_value"] / base - 1) * 100
    assert abs(crescimento - ativo["monthly_growth_pct"]) < 0.05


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
