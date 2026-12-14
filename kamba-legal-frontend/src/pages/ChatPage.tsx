import { useRef, useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from '../components/ui/card';
import { ChatMessages, type Message } from '../components/ChatMessages';
import { ChatInput } from '../components/ChatInput';
import { askQuestion, errorMessage } from '../lib/api';

const ChatPage = () => {
  const nextId = useRef(1);
  const [messages, setMessages] = useState<Message[]>([
    { id: 0, role: 'assistant', content: 'Olá! Como posso ajudar?' }
  ]);

  // Substitui a mensagem "A pensar..." pela resposta ou pelo erro.
  const replacePending = (content: string) => {
    setMessages(current =>
      current.map(msg => (msg.pending ? { ...msg, content, pending: false } : msg))
    );
  };

  const { mutate: sendMessage, isPending } = useMutation({
    mutationFn: askQuestion,
    onSuccess: (answer) => replacePending(answer),
    onError: (error) => {
      console.error("Erro ao contactar a API:", error);
      replacePending(errorMessage(error));
    },
  });

  const handleSendMessage = (content: string) => {
    const userMessage: Message = { id: nextId.current++, role: 'user', content };
    const thinkingMessage: Message = { id: nextId.current++, role: 'assistant', content: 'A pensar...', pending: true };

    setMessages(current => [...current, userMessage, thinkingMessage]);
    sendMessage(content);
  };

  return (
    <div className="flex min-h-dvh items-center justify-center bg-gray-100 sm:p-4 dark:bg-gray-900">
      <Card className="grid h-dvh w-full grid-rows-[auto_minmax(0,1fr)_auto] rounded-none sm:h-[700px] sm:max-h-[calc(100dvh-2rem)] sm:w-[440px] sm:rounded-lg">
        <CardHeader>
          <CardTitle>Kamba Legal AI</CardTitle>
        </CardHeader>
        <CardContent className="min-h-0 overflow-y-auto p-0">
          <ChatMessages messages={messages} />
        </CardContent>
        <CardFooter>
          <ChatInput onSendMessage={handleSendMessage} isLoading={isPending} />
        </CardFooter>
      </Card>
    </div>
  );
};

export default ChatPage;
