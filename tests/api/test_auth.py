import os
import requests


def test_login_sucesso(base_url):
    """Testa login com credenciais válidas."""

    payload = {
        "username": os.getenv("TEST_USER"),
        "password": os.getenv("TEST_PASSWORD")
    }

    response = requests.post(
        f"{base_url}/api/login",
        json=payload
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data.get("token_type") == "bearer"


def test_login_credenciais_invalidas(base_url):
    """Testa login com credenciais inválidas."""

    payload = {
        "username": "usuario_invalido",
        "password": "senha_invalida"
    }

    response = requests.post(
        f"{base_url}/api/login",
        json=payload
    )

    assert response.status_code == 400
    assert response.json().get("detail") == (
        "Usuário ou senha incorretos"
    )
