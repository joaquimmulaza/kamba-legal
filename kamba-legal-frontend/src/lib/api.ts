import axios from 'axios';

const PRODUCTION_API_URL = 'https://kamba-legal-backend-service-905657733997.us-central1.run.app';

export const API_URL = (import.meta.env.VITE_API_URL || PRODUCTION_API_URL).replace(/\/+$/, '');

export const MAX_PROMPT_CHARS = 2000;

const REQUEST_TIMEOUT_MS = 60_000;

export async function askQuestion(prompt: string): Promise<string> {
  const response = await axios.post<{ response: string }>(
    `${API_URL}/chat`,
    { prompt },
    { timeout: REQUEST_TIMEOUT_MS },
  );
  return response.data.response;
}

/** Mensagem para o utilizador quando a pergunta falha. */
export function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const status = error.response?.status;
    if (status === 429) {
      const wait = Number(error.response?.headers?.['retry-after']);
      const minutes = Number.isFinite(wait) && wait > 0 ? Math.ceil(wait / 60) : null;
      return minutes
        ? `Fez muitas perguntas seguidas. Tente outra vez daqui a ${minutes} ${minutes === 1 ? 'minuto' : 'minutos'}.`
        : 'Fez muitas perguntas seguidas. Espere um pouco e tente outra vez.';
    }
    if (status === 422) {
      return `A pergunta tem de ter entre 1 e ${MAX_PROMPT_CHARS} caracteres.`;
    }
    if (error.code === 'ECONNABORTED') {
      return 'A resposta está a demorar demasiado. Tente outra vez.';
    }
    if (!error.response) {
      return 'Não foi possível ligar ao servidor. Verifique a internet e tente outra vez.';
    }
  }
  return 'Desculpe, ocorreu um erro. Tente novamente mais tarde.';
}
