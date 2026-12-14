import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { ChatMessage } from './ChatMessage';

describe('ChatMessage', () => {
  it('mostra listas e negrito das respostas em vez dos símbolos crus', () => {
    const { container } = render(
      <ChatMessage role="assistant" content={'Para tirar o BI:\n\n1. Vá ao **posto de identificação**.\n2. Leve a cédula.'} />,
    );
    expect(container.querySelectorAll('ol li')).toHaveLength(2);
    expect(screen.getByText('posto de identificação').tagName).toBe('STRONG');
    expect(container.textContent).not.toContain('**');
  });

  it('não interpreta HTML vindo da resposta', () => {
    const { container } = render(<ChatMessage role="assistant" content={'<img src=x onerror="alert(1)">'} />);
    expect(container.querySelector('img')).toBeNull();
  });

  it('abre ligações num separador novo e seguro', () => {
    render(<ChatMessage role="assistant" content={'[SIAC](https://example.com)'} />);
    const link = screen.getByRole('link', { name: 'SIAC' });
    expect(link).toHaveAttribute('target', '_blank');
    expect(link).toHaveAttribute('rel', 'noopener noreferrer');
  });

  it('mantém as quebras de linha das mensagens do utilizador', () => {
    render(<ChatMessage role="user" content={'linha 1\nlinha 2'} />);
    expect(screen.getByText(/linha 1/)).toHaveClass('whitespace-pre-wrap');
  });
});
