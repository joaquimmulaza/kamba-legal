import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import axios, { AxiosError, AxiosHeaders, type AxiosResponse } from 'axios';
import { afterEach, describe, expect, it, vi } from 'vitest';
import ChatPage from './ChatPage';

function renderPage() {
  const client = new QueryClient({ defaultOptions: { mutations: { retry: false } } });
  return render(
    <QueryClientProvider client={client}>
      <ChatPage />
    </QueryClientProvider>,
  );
}

afterEach(() => vi.restoreAllMocks());

describe('ChatPage', () => {
  it('envia a pergunta sem espaços e mostra a resposta no lugar de "A pensar..."', async () => {
    const post = vi.spyOn(axios, 'post').mockResolvedValue({ data: { response: '1. Primeiro passo' } });
    vi.spyOn(console, 'error').mockImplementation(() => {});
    renderPage();

    await userEvent.type(screen.getByLabelText('A sua pergunta'), '  Como tirar o BI?  {enter}');

    expect(await screen.findByText('Primeiro passo')).toBeInTheDocument();
    expect(screen.queryByText('A pensar...')).not.toBeInTheDocument();
    expect(screen.getByText('Como tirar o BI?')).toBeInTheDocument();
    expect(post).toHaveBeenCalledWith(expect.stringMatching(/\/chat$/), { prompt: 'Como tirar o BI?' }, expect.anything());
  });

  it('mostra uma mensagem clara quando há muitas perguntas seguidas', async () => {
    const response = { status: 429, statusText: '', data: {}, headers: { 'retry-after': '120' }, config: { headers: new AxiosHeaders() } } as AxiosResponse;
    vi.spyOn(axios, 'post').mockRejectedValue(new AxiosError('x', '429', undefined, undefined, response));
    vi.spyOn(console, 'error').mockImplementation(() => {});
    renderPage();

    await userEvent.type(screen.getByLabelText('A sua pergunta'), 'Olá{enter}');

    expect(await screen.findByText('Fez muitas perguntas seguidas. Tente outra vez daqui a 2 minutos.')).toBeInTheDocument();
  });

  it('não envia perguntas só com espaços', async () => {
    const post = vi.spyOn(axios, 'post');
    renderPage();
    await userEvent.type(screen.getByLabelText('A sua pergunta'), '   ');
    expect(screen.getByRole('button', { name: 'Enviar pergunta' })).toBeDisabled();
    expect(post).not.toHaveBeenCalled();
  });
});
