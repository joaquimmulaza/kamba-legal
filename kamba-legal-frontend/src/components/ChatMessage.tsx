// src/components/ChatMessage.tsx
import Markdown from "react-markdown";
import { cn } from "../lib/utils";

interface ChatMessageProps {
  role: 'user' | 'assistant';
  content: string;
  pending?: boolean;
}

export function ChatMessage({ role, content, pending }: ChatMessageProps) {
  const isUser = role === 'user';
  return (
    <div className={cn('flex', isUser ? 'justify-end' : 'justify-start')}>
      <div
        className={cn(
          'max-w-[85%] rounded-lg px-4 py-2 text-sm leading-relaxed text-white break-words',
          isUser ? 'bg-blue-600' : 'bg-gray-700',
          pending && 'motion-safe:animate-pulse',
        )}
      >
        {isUser ? (
          <p className="whitespace-pre-wrap">{content}</p>
        ) : (
          <div className="space-y-2 [&_ol]:list-decimal [&_ol]:space-y-1 [&_ol]:pl-5 [&_ul]:list-disc [&_ul]:space-y-1 [&_ul]:pl-5 [&_strong]:font-semibold [&_h1]:font-semibold [&_h2]:font-semibold [&_h3]:font-semibold [&_a]:underline">
            <Markdown
              components={{
                a: ({ href, children }) => (
                  <a href={href} target="_blank" rel="noopener noreferrer">
                    {children}
                  </a>
                ),
              }}
            >
              {content}
            </Markdown>
          </div>
        )}
      </div>
    </div>
  );
}
