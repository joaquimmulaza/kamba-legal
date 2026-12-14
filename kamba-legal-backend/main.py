import logging
import math
import os

import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from rate_limit import RateLimiter

# Carrega as variáveis de ambiente do ficheiro .env
load_dotenv()

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("kamba-legal")

# --- Configuração ---
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("A variável de ambiente GEMINI_API_KEY não foi definida.")

MAX_PROMPT_CHARS = int(os.getenv("MAX_PROMPT_CHARS", "2000"))
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "20"))
RATE_LIMIT_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "600"))

# Só estes sites podem chamar a API a partir do browser.
DEFAULT_ALLOWED_ORIGINS = (
    "https://kamba-legal-v2.web.app,"
    "https://kamba-legal-v2.firebaseapp.com,"
    "http://localhost:5173"
)
ALLOWED_ORIGINS = [
    o.strip() for o in os.getenv("ALLOWED_ORIGINS", DEFAULT_ALLOWED_ORIGINS).split(",") if o.strip()
]

genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash-lite')

rate_limiter = RateLimiter(RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW_SECONDS)


# --- Modelos Pydantic ---
class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=MAX_PROMPT_CHARS)

    @field_validator("prompt")
    @classmethod
    def prompt_nao_vazio(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("A pergunta não pode estar vazia.")
        return value


class ChatResponse(BaseModel):
    response: str


# --- Aplicação FastAPI ---
app = FastAPI(
    title="Kamba Legal API",
    description="API para a plataforma de assistência digital Kamba Legal.",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def client_ip(request: Request) -> str:
    """IP do cliente. No Cloud Run, o último valor de X-Forwarded-For é o
    que a Google acrescenta; os anteriores podem ser inventados pelo cliente."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        last = forwarded.split(",")[-1].strip()
        if last:
            return last
    return request.client.host if request.client else "desconhecido"


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Bem-vindo à API do Kamba Legal!"}


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(chat_request: ChatRequest, request: Request):
    """Recebe um prompt do utilizador, envia para a Gemini API e retorna a resposta."""
    wait = rate_limiter.check(client_ip(request))
    if wait:
        raise HTTPException(
            status_code=429,
            detail="Fez muitas perguntas seguidas. Espere um pouco e tente outra vez.",
            headers={"Retry-After": str(math.ceil(wait))},
        )
    try:
        # No futuro, aqui iremos adicionar o contexto dos teus documentos (RAG)
        full_prompt = f"""
        Você é um assistente especializado em processos burocráticos de Angola.
        Responda à seguinte pergunta de forma clara, concisa e passo a passo,
        como se estivesse a ajudar um cidadão comum.

        Pergunta: {chat_request.prompt}
        """
        # Chama a API da Gemini
        gemini_response = await model.generate_content_async(full_prompt)
        # Extrai e limpa o texto da resposta
        response_text = gemini_response.text.strip()
        if not response_text:
            raise ValueError("Resposta vazia do Gemini")
        return ChatResponse(response=response_text)
    except Exception:
        logger.exception("Erro ao chamar a API do Gemini")
        raise HTTPException(status_code=500, detail="Erro ao processar a sua pergunta.")
