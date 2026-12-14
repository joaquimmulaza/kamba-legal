from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import main
from rate_limit import RateLimiter


@pytest.fixture
def client(monkeypatch):
    calls = []

    async def fake_generate(prompt):
        calls.append(prompt)
        return SimpleNamespace(text="  1. Vá ao posto de identificação.\n2. Leve a cédula.  ")

    monkeypatch.setattr(main.model, "generate_content_async", fake_generate)
    monkeypatch.setattr(main, "rate_limiter", RateLimiter(max_requests=100, window_seconds=60))
    c = TestClient(main.app)
    c.calls = calls
    return c


def test_raiz_responde_ok(client):
    assert client.get("/").json()["status"] == "ok"


def test_chat_devolve_a_resposta_do_gemini(client):
    r = client.post("/chat", json={"prompt": "  Como tirar o BI?  "})
    assert r.status_code == 200
    assert r.json() == {"response": "1. Vá ao posto de identificação.\n2. Leve a cédula."}
    assert "Pergunta: Como tirar o BI?" in client.calls[0]


@pytest.mark.parametrize("prompt", ["", "   ", "x" * (main.MAX_PROMPT_CHARS + 1)])
def test_chat_recusa_perguntas_invalidas_sem_chamar_o_gemini(client, prompt):
    r = client.post("/chat", json={"prompt": prompt})
    assert r.status_code == 422
    assert client.calls == []


def test_chat_aceita_pergunta_no_tamanho_maximo(client):
    r = client.post("/chat", json={"prompt": "x" * main.MAX_PROMPT_CHARS})
    assert r.status_code == 200


def test_chat_devolve_500_sem_detalhes_quando_o_gemini_falha(client, monkeypatch):
    async def boom(prompt):
        raise RuntimeError("API key not valid: segredo")

    monkeypatch.setattr(main.model, "generate_content_async", boom)
    r = client.post("/chat", json={"prompt": "Olá"})
    assert r.status_code == 500
    assert r.json() == {"detail": "Erro ao processar a sua pergunta."}


def test_chat_devolve_500_quando_a_resposta_vem_vazia(client, monkeypatch):
    async def vazio(prompt):
        return SimpleNamespace(text="   ")

    monkeypatch.setattr(main.model, "generate_content_async", vazio)
    assert client.post("/chat", json={"prompt": "Olá"}).status_code == 500


def test_chat_limita_pedidos_por_ip(client, monkeypatch):
    monkeypatch.setattr(main, "rate_limiter", RateLimiter(max_requests=2, window_seconds=600))
    headers = {"X-Forwarded-For": "1.2.3.4"}
    assert client.post("/chat", json={"prompt": "a"}, headers=headers).status_code == 200
    assert client.post("/chat", json={"prompt": "b"}, headers=headers).status_code == 200
    r = client.post("/chat", json={"prompt": "c"}, headers=headers)
    assert r.status_code == 429
    assert int(r.headers["Retry-After"]) > 0
    # Outro IP continua a poder perguntar.
    assert client.post("/chat", json={"prompt": "d"}, headers={"X-Forwarded-For": "5.6.7.8"}).status_code == 200
    assert len(client.calls) == 3


def test_ip_inventado_pelo_cliente_nao_contorna_o_limite(client, monkeypatch):
    monkeypatch.setattr(main, "rate_limiter", RateLimiter(max_requests=1, window_seconds=600))
    assert client.post("/chat", json={"prompt": "a"}, headers={"X-Forwarded-For": "falso-1, 9.9.9.9"}).status_code == 200
    r = client.post("/chat", json={"prompt": "b"}, headers={"X-Forwarded-For": "falso-2, 9.9.9.9"})
    assert r.status_code == 429


def test_cors_so_aceita_os_sites_do_kamba_legal(client):
    preflight = {"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"}
    bom = client.options("/chat", headers={"Origin": "https://kamba-legal-v2.web.app", **preflight})
    assert bom.headers.get("access-control-allow-origin") == "https://kamba-legal-v2.web.app"
    assert "access-control-allow-credentials" not in bom.headers
    mau = client.options("/chat", headers={"Origin": "https://site-estranho.example", **preflight})
    assert "access-control-allow-origin" not in mau.headers
