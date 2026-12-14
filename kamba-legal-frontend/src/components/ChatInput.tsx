// src/components/ChatInput.tsx
import { useState, type FormEvent } from "react";
import { Button } from "./ui/button";
import { Input } from "./ui/input";
import { SendHorizontal } from "lucide-react";
import { MAX_PROMPT_CHARS } from "../lib/api";

interface ChatInputProps {
  onSendMessage: (content: string) => void;
  isLoading: boolean;
}

export function ChatInput({ onSendMessage, isLoading }: ChatInputProps) {
  const [inputValue, setInputValue] = useState('');

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const content = inputValue.trim();
    if (!content || isLoading) return;

    onSendMessage(content);
    setInputValue('');
  };

  return (
    <form onSubmit={handleSubmit} className="flex items-center w-full space-x-2">
      <Input
        value={inputValue}
        onChange={(e) => setInputValue(e.target.value)}
        className="flex-1"
        placeholder="Escreva a sua pergunta..."
        aria-label="A sua pergunta"
        maxLength={MAX_PROMPT_CHARS}
        disabled={isLoading}
      />
      <Button type="submit" size="icon" disabled={isLoading || !inputValue.trim()} aria-label="Enviar pergunta">
        <SendHorizontal className="h-4 w-4" />
      </Button>
    </form>
  );
}
