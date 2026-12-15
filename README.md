# Kamba Legal 🇦🇴⚖️

> **Assistente digital de processos burocráticos para Angola**

Kamba Legal é uma plataforma de inteligência artificial que auxilia cidadãos angolanos a navegar em processos burocráticos de forma clara, simples e acessível. O assistente responde a perguntas sobre documentação, procedimentos legais e serviços públicos em Angola, guiando o utilizador passo a passo como se tivesse um especialista ao seu lado.

---

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Arquitetura](#arquitetura)
- [Tecnologias](#tecnologias)
- [Pré-requisitos](#pré-requisitos)
- [Configuração e Instalação](#configuração-e-instalação)
  - [Backend](#backend)
  - [Frontend](#frontend)
- [Variáveis de Ambiente](#variáveis-de-ambiente)
- [Execução Local](#execução-local)
- [Deploy](#deploy)
  - [Backend — Google Cloud Run](#backend--google-cloud-run)
  - [Frontend — Firebase Hosting](#frontend--firebase-hosting)
- [Endpoints da API](#endpoints-da-api)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Roadmap](#roadmap)

---

## Visão Geral

Kamba Legal resolve um problema real: a burocracia angolana é complexa e muitos cidadãos não sabem quais os documentos necessários, os passos a seguir ou onde se dirigir para resolver os seus assuntos. O assistente usa o modelo de linguagem **Gemini** da Google para fornecer respostas contextualizadas, claras e passo a passo.

**Fluxo principal:**

1. O utilizador abre o chat na interface web.
2. Escreve a sua pergunta (ex: "Como tirar o BI em Angola?").
3. O frontend envia a pergunta à API do backend.
4. O backend constrói um prompt especializado e consulta a **Gemini AI**.
5. A resposta é devolvida ao utilizador de forma clara e estruturada.

---

## Arquitetura

O projeto está dividido em dois serviços independentes:

```
kamba-legal/
├── kamba-legal-backend/   # API REST em Python (FastAPI)
└── kamba-legal-frontend/  # SPA em React + TypeScript
```

```
┌─────────────────────────────────────────────────────────┐
│                      Utilizador                         │
│                  (Browser / PWA)                        │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTPS
┌──────────────────────▼──────────────────────────────────┐
│           Frontend — Firebase Hosting                   │
│           React 19 + Vite + TailwindCSS v4              │
│           (kamba-legal-v2.web.app)                      │
└──────────────────────┬──────────────────────────────────┘
                       │ POST /chat  (axios)
┌──────────────────────▼──────────────────────────────────┐
│           Backend — Google Cloud Run                    │
│           FastAPI + Uvicorn + Python 3.11               │
│    (kamba-legal-backend-service.us-central1.run.app)    │
└──────────────────────┬──────────────────────────────────┘
                       │ google-genai SDK
┌──────────────────────▼──────────────────────────────────┐
│           Google Gemini AI                              │
│           (gemini-2.5-flash-lite)                       │
└─────────────────────────────────────────────────────────┘
```

---

## Tecnologias

### Backend
| Tecnologia | Versão | Propósito |
|---|---|---|
| Python | 3.11 | Linguagem principal |
| FastAPI | latest | Framework web assíncrono |
| Uvicorn | latest | Servidor ASGI |
| google-genai | 3.x | SDK oficial para Gemini AI |
| python-dotenv | latest | Gestão de variáveis de ambiente |
| Docker | — | Containerização para Cloud Run |

### Frontend
| Tecnologia | Versão | Propósito |
|---|---|---|
| React | 19 | Biblioteca de UI |
| TypeScript | ~5.9 | Tipagem estática |
| Vite | 7 | Bundler e dev server |
| TailwindCSS | v4 | Estilização utility-first |
| shadcn/ui (Radix UI) | latest | Componentes de UI acessíveis |
| TanStack Query | v5 | Gestão de estado assíncrono e cache |
| Axios | v1 | Cliente HTTP |
| react-markdown | v10 | Mostrar as respostas (listas, negrito) |
| Vitest | v5 | Testes |
| Lucide React | latest | Ícones |
| Firebase Hosting | — | Hosting do frontend |

---

## Pré-requisitos

Certifique-se de ter instalado:

- **Node.js** `>= 18.x` e **npm** `>= 9.x`
- **Python** `>= 3.11`
- **pip** (gestor de pacotes Python)
- **Docker** (apenas necessário para build do backend em produção)
- **Firebase CLI** (`npm install -g firebase-tools`) — apenas para deploy do frontend
- **Google Cloud SDK** (`gcloud`) — apenas para deploy do backend
- Uma **chave de API do Gemini** obtida em [Google AI Studio](https://aistudio.google.com/app/apikey)

---

## Configuração e Instalação

### Backend

```bash
# 1. Entrar na pasta do backend
cd kamba-legal-backend

# 2. Criar e activar o ambiente virtual Python
python -m venv venv

# Windows
.\venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Configurar as variáveis de ambiente
# Criar o ficheiro .env (ver secção "Variáveis de Ambiente")
```

### Frontend

```bash
# 1. Entrar na pasta do frontend
cd kamba-legal-frontend

# 2. Instalar as dependências
npm install
```

---

## Variáveis de Ambiente

### Backend — `kamba-legal-backend/.env`

```env
# Obrigatório: Chave de API do Google Gemini
# Obter em: https://aistudio.google.com/app/apikey
GEMINI_API_KEY="a-sua-chave-aqui"

# Opcionais (valores por omissão entre parênteses)
# Sites que podem chamar a API, separados por vírgulas
# (https://kamba-legal-v2.web.app, https://kamba-legal-v2.firebaseapp.com, http://localhost:5173)
ALLOWED_ORIGINS="https://kamba-legal-v2.web.app,http://localhost:5173"
# Expressão regular para os canais de pré-visualização do Firebase; vazio desliga
ALLOWED_ORIGIN_REGEX="https://kamba-legal-v2--[a-z0-9-]+\.web\.app"
# Modelo do Gemini (gemini-2.5-flash-lite)
GEMINI_MODEL=gemini-2.5-flash-lite
# Segundos à espera do Gemini antes de desistir (45)
GEMINI_TIMEOUT_SECONDS=45
# Tamanho máximo da resposta, em tokens (2048)
MAX_OUTPUT_TOKENS=2048
# Tamanho máximo de uma pergunta, em caracteres (2000)
MAX_PROMPT_CHARS=2000
# Perguntas permitidas por IP em cada janela (20 em 600 segundos)
RATE_LIMIT_REQUESTS=20
RATE_LIMIT_WINDOW_SECONDS=600
```

> O limite por IP é guardado em memória, por isso vale por instância do Cloud Run. Para controlar o custo total, limite também o número máximo de instâncias (`--max-instances`).

> ⚠️ **Nunca commite o ficheiro `.env` com a chave real para o repositório.** O `.gitignore` já está configurado para o excluir.

### Frontend — `kamba-legal-frontend/.env`

```env
# Opcional: endereço da API. Sem esta variável, usa a API de produção.
VITE_API_URL=http://localhost:8080
```

Há um exemplo em `kamba-legal-frontend/.env.example`.

---

## Execução Local

### Backend

```bash
# Dentro de kamba-legal-backend/ com o venv activado
uvicorn main:app --reload --port 8080
```

A API ficará disponível em `http://localhost:8080`.  
A documentação interactiva (Swagger UI) estará em `http://localhost:8080/docs`.

### Testes do backend

```bash
# Dentro de kamba-legal-backend/ com o venv activado
pip install -r requirements-dev.txt
pytest
```

Os testes simulam o Gemini, por isso não gastam a chave nem precisam de internet.

### Frontend

```bash
# Dentro de kamba-legal-frontend/
npm run dev
```

O frontend ficará disponível em `http://localhost:5173`.

> **Nota:** para usar o backend local, crie `kamba-legal-frontend/.env` com `VITE_API_URL=http://localhost:8080` e reinicie o `npm run dev`.

Testes do frontend (Vitest + Testing Library):

```bash
npm test
```

---

## Integração contínua

O GitHub Actions (`.github/workflows/ci.yml`) corre em cada PR e em cada push para `main`:

- **Backend:** `pytest` e `pip-audit`.
- **Frontend:** `npm run lint`, `npm test`, `npm run build` e `npm audit` (dependências de produção).

O deploy continua manual (ver abaixo).

---

## Deploy

### Backend — Google Cloud Run

O backend é containerizado com Docker (utilizador sem privilégios, `uvicorn` em forma exec) e alojado no **Google Cloud Run** (região `us-central1`). A imagem vai para o **Artifact Registry** e a chave do Gemini fica no **Secret Manager**, nunca na linha de comandos nem nas variáveis visíveis do serviço.

Preparação, uma só vez por projeto do Google Cloud (os comandos estão também no topo do script):

```bash
gcloud services enable run.googleapis.com artifactregistry.googleapis.com \
  cloudbuild.googleapis.com secretmanager.googleapis.com
gcloud artifacts repositories create kamba-legal --repository-format=docker --location=us-central1
printf '%s' 'A_TUA_CHAVE' | gcloud secrets create gemini-api-key --data-file=-
gcloud secrets add-iam-policy-binding gemini-api-key \
  --member="serviceAccount:NUMERO_DO_PROJETO-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"
```

Cada publicação:

```bash
# Dentro de kamba-legal-backend/
PROJECT_ID=o-teu-projeto ./deploy/deploy-backend.sh
```

O script constrói a imagem com o Cloud Build, publica o serviço e chama `GET /` no fim. Por omissão usa:

| Opção | Valor | Porquê |
|---|---|---|
| `--max-instances` | 3 (`MAX_INSTANCES`) | Teto de custo: o limite por IP vale por instância |
| `--min-instances` | 0 | Sem custo quando ninguém usa |
| `--concurrency` | 40 | Cada pedido passa quase todo o tempo à espera do Gemini |
| `--memory` / `--cpu` | 512Mi / 1 | Chega para FastAPI + SDK do Gemini |
| `--timeout` | 60 s | O backend desiste do Gemini aos 45 s |
| `ALLOWED_ORIGINS` | os dois domínios do Firebase | CORS só para o frontend de produção |

Para trocar a chave: `printf '%s' 'NOVA_CHAVE' | gcloud secrets versions add gemini-api-key --data-file=-` e voltar a correr o script.

URL de produção do backend:
```
https://kamba-legal-backend-service-905657733997.us-central1.run.app
```

### Frontend — Firebase Hosting

O frontend é alojado no **Firebase Hosting** sob o projecto `kamba-legal-v2`. O `firebase.json` envia cabeçalhos de segurança (CSP, HSTS, `nosniff`, `Referrer-Policy`, `Permissions-Policy`) e cache longa para os ficheiros em `/assets`.

> Se o URL do backend mudar, atualize também o `connect-src` da CSP em `firebase.json`, senão o browser bloqueia as perguntas.

```bash
# Dentro de kamba-legal-frontend/

# 1. Build de produção
npm run build

# 2. Login no Firebase (apenas primeira vez)
firebase login

# 3. Testar primeiro num canal de pré-visualização (URL temporário, expira em 7 dias;
#    o backend aceita estes endereços por omissão)
firebase hosting:channel:deploy teste --expires 7d

# 4. Publicar em produção
firebase deploy --only hosting
```

URL de produção do frontend:
```
https://kamba-legal-v2.web.app
```

---

## Endpoints da API

A documentação completa e interactiva está disponível em `/docs` (Swagger UI) após iniciar o servidor.

### `GET /`
Verifica o estado da API.

**Resposta:**
```json
{
  "status": "ok",
  "message": "Bem-vindo à API do Kamba Legal!"
}
```

---

### `POST /chat`
Envia uma pergunta ao assistente de IA.

**Request Body:**
```json
{
  "prompt": "Como tirar a carta de condução em Angola?"
}
```

**Response (200):**
```json
{
  "response": "Para tirar a carta de condução em Angola, siga estes passos:\n\n1. ..."
}
```

**Response (422):** pergunta vazia ou com mais de 2000 caracteres.

**Response (429):** demasiadas perguntas do mesmo IP; o cabeçalho `Retry-After` diz quantos segundos esperar.

**Response (500):**
```json
{
  "detail": "Erro ao processar a sua pergunta."
}
```

---

## Estrutura do Projeto

```
kamba-legal/
│
├── kamba-legal-backend/
│   ├── main.py                  # Ponto de entrada da API FastAPI
│   ├── requirements.txt         # Dependências Python
│   ├── Dockerfile               # Contentor (utilizador sem privilégios)
│   ├── deploy/deploy-backend.sh # Publicação no Cloud Run
│   ├── .env                     # Variáveis de ambiente (não versionado)
│   ├── .dockerignore
│   └── .gitignore
│
└── kamba-legal-frontend/
    ├── src/
    │   ├── main.tsx             # Ponto de entrada React (QueryClientProvider)
    │   ├── App.tsx              # Componente raiz
    │   ├── index.css            # Design system (tokens CSS, Tailwind)
    │   ├── pages/
    │   │   └── ChatPage.tsx     # Página principal do chat
    │   ├── components/
    │   │   ├── ChatMessage.tsx  # Balão de mensagem individual
    │   │   ├── ChatMessages.tsx # Lista de mensagens da conversa
    │   │   ├── ChatInput.tsx    # Campo de input e botão de envio
    │   │   └── ui/              # Componentes shadcn/ui (Card, Button, Input…)
    │   └── lib/
    │       ├── api.ts           # Chamada à API e mensagens de erro
    │       └── utils.ts         # Utilitário `cn()` para merge de classes
    ├── index.html
    ├── package.json
    ├── vite.config.ts
    ├── tsconfig.json
    ├── firebase.json            # Configuração do Firebase Hosting
    └── .firebaserc              # Projecto Firebase: kamba-legal-v2
```

---

## Roadmap

O comentário no `main.py` já antecipa a próxima grande evolução do projecto:

- [ ] **RAG (Retrieval-Augmented Generation)** — Integrar uma base de conhecimento com documentos oficiais angolanos (leis, formulários, regulamentos) para respostas mais precisas e fundamentadas.
- [ ] **Histórico de conversa** — Persistir o contexto da sessão para respostas mais coerentes em conversas longas.
- [ ] **Autenticação de utilizadores** — Perfis de utilizador para guardar histórico e preferências.
- [ ] **Categorias de processos** — Interface com categorias predefinidas (Documentação Civil, Imigração, Tributação, etc.).
- [ ] **Suporte multilingue** — Respostas em Português e línguas nacionais angolanas.
- [ ] **Aplicação móvel** — PWA ou app nativa para acesso offline.

---

## Licença

Este projecto é privado e de uso interno. Todos os direitos reservados.
