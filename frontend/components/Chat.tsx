"use client";

import { useChat } from "@/hooks/useChat";
import { chatService } from "@/lib/chatService";
import { MessageList } from "./MessageList";
import { Composer } from "./Composer";

export function Chat() {
  const { messages, loading, send, stop } = useChat(chatService);

  return (
    <main className="chat">
      <MessageList messages={messages} loading={loading} />
      <Composer loading={loading} onSend={send} onStop={stop} />
    </main>
  );
}