// src/components/ChatMessages.tsx
import { useEffect, useRef } from "react";
import { ChatMessage } from "./ChatMessage";

export interface Message {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  pending?: boolean;
}

interface ChatMessagesProps {
  messages: Message[];
}

export function ChatMessages({ messages }: ChatMessagesProps) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView?.({ behavior: 'smooth', block: 'end' });
  }, [messages]);

  return (
    <div className="space-y-4 p-4" role="log" aria-live="polite" aria-label="Conversa">
      {messages.map((msg) => (
        <ChatMessage key={msg.id} role={msg.role} content={msg.content} pending={msg.pending} />
      ))}
      <div ref={endRef} />
    </div>
  );
}
