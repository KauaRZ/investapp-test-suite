import os

import pytest
import requests

PEDIDO_VALIDO = {
    "asset_name": "CDB",
    "amount": 100.0,
    "purchase_price": 1.0,
    "days_invested": 10,
    "planned_days": 365,
}


def chamar(metodo, base_url, caminho, headers=None, corpo=None):
    """Faz uma chamada HTTP à API e devolve a resposta."""
    return requests.request(
        metodo, f"{base_url}{caminho}", json=corpo, headers=headers
    )


def apagar_se_criado(base_url, auth_headers, resposta):
    """Limpeza: apaga o investimento que a API criou por engano."""
    if resposta.status_code == 201:
        caminho = f"/api/investments/{resposta.json()['id']}"
        chamar("DELETE", base_url, caminho, auth_headers)


# ---------- 401: sem token ou com token inválido ----------


@pytest.mark.parametrize(
    "metodo, caminho, corpo",
    [
        ("GET", "/api/investments", None),
        ("POST", "/api/investments", PEDIDO_VALIDO),
        ("POST", "/api/simulate/yield-monthly", {"months": 12}),
        ("POST", "/api/simulate/tax-withdrawal", {"target_amount": 100}),
    ],
)
def test_sem_token_retorna_401(base_url, metodo, caminho, corpo):
    """Rotas protegidas sem token devem responder 401."""
    response = chamar(metodo, base_url, caminho, corpo=corpo)
    assert response.status_code == 401


def test_token_invalido_retorna_401(base_url):
    """Token falso deve responder 401."""
    headers = {"Authorization": "Bearer token.invalido.123"}
    response = chamar("GET", base_url, "/api/investments", headers)
    assert response.status_code == 401
    assert response.json()["detail"] == "Token inválido ou expirado"


# ---------- 400 e 404 ----------


def test_login_senha_errada_retorna_400(base_url):
    """Login com senha errada deve responder 400."""
    corpo = {
        "username": os.getenv("TEST_USER"),
        "password": "senha-errada-123",
    }
    response = chamar("POST", base_url, "/api/login", corpo=corpo)
    assert response.status_code == 400
    assert response.json()["detail"] == "Usuário ou senha incorretos"


def test_excluir_investimento_inexistente_retorna_404(
    base_url, auth_headers
):
    """Apagar um id que não existe deve responder 404."""
    response = chamar(
        "DELETE", base_url, "/api/investments/999999999", auth_headers
    )
    assert response.status_code == 404


# ---------- 422: dados com formato errado ----------


def test_criar_investimento_sem_campos_retorna_422(base_url, auth_headers):
    """Corpo vazio deve responder 422."""
    response = chamar(
        "POST", base_url, "/api/investments", auth_headers, {}
    )
    assert response.status_code == 422


def test_criar_investimento_amount_texto_retorna_422(base_url, auth_headers):
    """amount com texto em vez de número deve responder 422."""
    corpo = {**PEDIDO_VALIDO, "amount": "abc"}
    response = chamar(
        "POST", base_url, "/api/investments", auth_headers, corpo
    )
    assert response.status_code == 422


def test_simulacao_months_texto_retorna_422(base_url, auth_headers):
    """months com texto deve responder 422."""
    response = chamar(
        "POST",
        base_url,
        "/api/simulate/yield-monthly",
        auth_headers,
        {"months": "abc"},
    )
    assert response.status_code == 422


def test_retirada_texto_retorna_422(base_url, auth_headers):
    """target_amount com texto deve responder 422."""
    response = chamar(
        "POST",
        base_url,
        "/api/simulate/tax-withdrawal",
        auth_headers,
        {"target_amount": "abc"},
    )
    assert response.status_code == 422


# ---------- Comportamentos suspeitos (o esperado é recusar) ----------
# Estes testes FALHAM de propósito: a API aceita o que deveria recusar.


def test_login_corpo_vazio_nao_deve_dar_erro_500(base_url):
    """Login sem dados deve ser 400/422 (validação), não 500."""
    response = chamar("POST", base_url, "/api/login", corpo={})
    assert response.status_code in (400, 422)


@pytest.mark.parametrize("valor", [0, -100.0])
def test_criar_investimento_valor_invalido_deve_ser_recusado(
    base_url, auth_headers, valor
):
    """amount zero ou negativo deve ser recusado (400/422)."""
    corpo = {**PEDIDO_VALIDO, "amount": valor}
    response = chamar(
        "POST", base_url, "/api/investments", auth_headers, corpo
    )
    try:
        assert response.status_code in (400, 422)
    finally:
        apagar_se_criado(base_url, auth_headers, response)


def test_simulacao_months_negativo_deve_ser_recusado(base_url, auth_headers):
    """months negativo deve ser recusado (400/422)."""
    response = chamar(
        "POST",
        base_url,
        "/api/simulate/yield-monthly",
        auth_headers,
        {"months": -1},
    )
    assert response.status_code in (400, 422)


def test_retirada_negativa_deve_ser_recusada(base_url, auth_headers):
    """target_amount negativo deve ser recusado (400/422)."""
    response = chamar(
        "POST",
        base_url,
        "/api/simulate/tax-withdrawal",
        auth_headers,
        {"target_amount": -50},
    )
    assert response.status_code in (400, 422)
