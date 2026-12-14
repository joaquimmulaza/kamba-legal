#!/usr/bin/env bash
# Publica o backend do Kamba Legal no Google Cloud Run.
#
# Antes da primeira vez (uma só vez, no teu projeto do Google Cloud):
#   gcloud services enable run.googleapis.com artifactregistry.googleapis.com \
#     cloudbuild.googleapis.com secretmanager.googleapis.com
#   gcloud artifacts repositories create kamba-legal --repository-format=docker --location=us-central1
#   printf '%s' 'A_TUA_CHAVE' | gcloud secrets create gemini-api-key --data-file=-
#   gcloud secrets add-iam-policy-binding gemini-api-key \
#     --member="serviceAccount:NUMERO_DO_PROJETO-compute@developer.gserviceaccount.com" \
#     --role="roles/secretmanager.secretAccessor"
#
# Uso (dentro de kamba-legal-backend/):
#   PROJECT_ID=o-teu-projeto ./deploy/deploy-backend.sh
set -euo pipefail

: "${PROJECT_ID:?Define PROJECT_ID com o id do projeto do Google Cloud}"
REGION="${REGION:-us-central1}"
SERVICE="${SERVICE:-kamba-legal-backend-service}"
REPOSITORY="${REPOSITORY:-kamba-legal}"
SECRET="${SECRET:-gemini-api-key}"
# Teto de custo: com 20 perguntas por IP em 10 min e por instância,
# poucas instâncias chegam para o tráfego atual.
MAX_INSTANCES="${MAX_INSTANCES:-3}"
ALLOWED_ORIGINS="${ALLOWED_ORIGINS:-https://kamba-legal-v2.web.app,https://kamba-legal-v2.firebaseapp.com}"

TAG="$(git rev-parse --short HEAD 2>/dev/null || date +%Y%m%d%H%M%S)"
IMAGE="${REGION}-docker.pkg.dev/${PROJECT_ID}/${REPOSITORY}/backend:${TAG}"

echo "A construir ${IMAGE}"
gcloud builds submit --project "${PROJECT_ID}" --tag "${IMAGE}" .

echo "A publicar ${SERVICE} em ${REGION}"
gcloud run deploy "${SERVICE}" \
  --project "${PROJECT_ID}" \
  --region "${REGION}" \
  --image "${IMAGE}" \
  --allow-unauthenticated \
  --set-secrets "GEMINI_API_KEY=${SECRET}:latest" \
  --set-env-vars "^@^ALLOWED_ORIGINS=${ALLOWED_ORIGINS}" \
  --max-instances "${MAX_INSTANCES}" \
  --min-instances 0 \
  --concurrency 40 \
  --cpu 1 \
  --memory 512Mi \
  --timeout 60

URL="$(gcloud run services describe "${SERVICE}" --project "${PROJECT_ID}" --region "${REGION}" --format='value(status.url)')"
echo "Publicado em ${URL}"
echo "Verificação:"
curl -fsS "${URL}/"
echo
