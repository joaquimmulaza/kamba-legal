import os

# A API recusa arrancar sem chave; nos testes o Gemini é sempre simulado.
os.environ.setdefault("GEMINI_API_KEY", "chave-de-teste")
