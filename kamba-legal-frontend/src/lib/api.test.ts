import { AxiosError, AxiosHeaders, type AxiosResponse } from 'axios';
import { describe, expect, it } from 'vitest';
import { errorMessage } from './api';

function httpError(status: number, headers: Record<string, string> = {}) {
  const response = {
    status,
    statusText: '',
    data: {},
    headers,
    config: { headers: new AxiosHeaders() },
  } as AxiosResponse;
  return new AxiosError('falhou', String(status), undefined, undefined, response);
}

describe('errorMessage', () => {
  it('explica o limite de perguntas com o tempo de espera', () => {
    expect(errorMessage(httpError(429, { 'retry-after': '90' }))).toBe(
      'Fez muitas perguntas seguidas. Tente outra vez daqui a 2 minutos.',
    );
    expect(errorMessage(httpError(429, { 'retry-after': '30' }))).toContain('1 minuto.');
    expect(errorMessage(httpError(429))).toBe('Fez muitas perguntas seguidas. Espere um pouco e tente outra vez.');
  });

  it('explica uma pergunta inválida', () => {
    expect(errorMessage(httpError(422))).toBe('A pergunta tem de ter entre 1 e 2000 caracteres.');
  });

  it('distingue falta de ligação e demora', () => {
    expect(errorMessage(new AxiosError('net', 'ERR_NETWORK'))).toContain('Verifique a internet');
    expect(errorMessage(new AxiosError('t', 'ECONNABORTED'))).toContain('demorar demasiado');
  });

  it('usa uma mensagem geral para o resto', () => {
    expect(errorMessage(httpError(500))).toBe('Desculpe, ocorreu um erro. Tente novamente mais tarde.');
    expect(errorMessage(new Error('x'))).toBe('Desculpe, ocorreu um erro. Tente novamente mais tarde.');
  });
});
