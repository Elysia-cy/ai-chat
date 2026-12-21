"use client";

import { useEffect, useRef } from "react";
import type { ChatMessage } from "@/lib/types";

export function MessageList({ messages, loading }: { messages: ChatMessage[]; loading: boolean }) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ block: "end" });
  }, [messages]);

  return (
    <div className="messages" role="log" aria-live="polite">
      {messages.length === 0 && <p className="empty">有什么可以帮你的？</p>}
      {messages.map((m, i) => {
        const pending = loading && i === messages.length - 1 && !m.content && !m.error;
        return (
          <div key={m.id} className={`msg ${m.role}`}>
            <div className="bubble">
              {pending ? "思考中…" : m.content}
              {m.error && <div className="error">出错了：{m.error}</div>}
            </div>
          </div>
        );
      })}
      <div ref={endRef} />
    </div>
  );
}