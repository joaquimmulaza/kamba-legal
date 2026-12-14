# Imagem oficial Python, a mesma versão usada no CI
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8080

WORKDIR /app

# Dependências primeiro, para o Docker reaproveitar esta camada
COPY requirements.txt .
RUN pip install -r requirements.txt

# Utilizador sem privilégios: se alguém explorar a app, não é root no contentor
RUN useradd --create-home --uid 10001 app
COPY --chown=app:app . .
USER app

EXPOSE 8080

# Forma "exec": o uvicorn recebe o SIGTERM do Cloud Run e fecha os pedidos com calma.
# O Cloud Run define PORT; sh -c só serve para ler essa variável.
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT} --no-server-header"]
