import asyncio
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import main
from rate_limit import RateLimiter


def fake_gemini(monkeypatch, generate):
    """Substitui o cliente do Gemini por um falso com a mesma forma."""
    fake = SimpleNamespace(aio=SimpleNamespace(models=SimpleNamespace(generate_content=generate)))
    monkeypatch.setattr(main, "client", fake)


@pytest.fixture
def client(monkeypatch):
    calls = []

    async def fake_generate(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(text="  1. Vá ao posto de identificação.\n2. Leve a cédula.  ", candidates=[])

    fake_gemini(monkeypatch, fake_generate)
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
    call = client.calls[0]
    # A pergunta vai sozinha; as regras vão como instrução de sistema.
    assert call["contents"] == "Como tirar o BI?"
    assert call["model"] == main.GEMINI_MODEL
    assert "Angola" in call["config"].system_instruction
    assert "Nunca inventes" in call["config"].system_instruction
    assert call["config"].max_output_tokens == main.MAX_OUTPUT_TOKENS


@pytest.mark.parametrize("prompt", ["", "   ", "x" * (main.MAX_PROMPT_CHARS + 1)])
def test_chat_recusa_perguntas_invalidas_sem_chamar_o_gemini(client, prompt):
    r = client.post("/chat", json={"prompt": prompt})
    assert r.status_code == 422
    assert client.calls == []


def test_chat_aceita_pergunta_no_tamanho_maximo(client):
    r = client.post("/chat", json={"prompt": "x" * main.MAX_PROMPT_CHARS})
    assert r.status_code == 200


def test_chat_devolve_500_sem_detalhes_quando_o_gemini_falha(client, monkeypatch):
    async def boom(**kwargs):
        raise RuntimeError("API key not valid: segredo")

    fake_gemini(monkeypatch, boom)
    r = client.post("/chat", json={"prompt": "Olá"})
    assert r.status_code == 500
    assert r.json() == {"detail": "Erro ao processar a sua pergunta."}


def test_chat_devolve_500_quando_a_resposta_vem_vazia(client, monkeypatch):
    async def vazio(**kwargs):
        return SimpleNamespace(text=None, candidates=[SimpleNamespace(finish_reason="SAFETY")])

    fake_gemini(monkeypatch, vazio)
    assert client.post("/chat", json={"prompt": "Olá"}).status_code == 500


def test_chat_devolve_500_quando_o_gemini_demora_demais(client, monkeypatch):
    async def lento(**kwargs):
        await asyncio.sleep(1)

    fake_gemini(monkeypatch, lento)
    monkeypatch.setattr(main, "GEMINI_TIMEOUT_SECONDS", 0.05)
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


@pytest.mark.parametrize(
    "origin, allowed",
    [
        ("https://kamba-legal-v2--teste-ab12cd34.web.app", True),
        ("https://kamba-legal-v2--x.web.app.site-estranho.example", False),
        ("https://outro-projeto--teste.web.app", False),
    ],
)
def test_cors_aceita_so_canais_de_previsualizacao_do_projeto(client, origin, allowed):
    preflight = {"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"}
    r = client.options("/chat", headers={"Origin": origin, **preflight})
    assert (r.headers.get("access-control-allow-origin") == origin) is allowed
