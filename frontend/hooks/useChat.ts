"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import type { ChatService } from "@/lib/chatService";
import type { ChatMessage } from "@/lib/types";

// crypto.randomUUID 在非 https 的局域网环境下不可用，这里用简单兜底
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 8);

export function useChat(service: ChatService) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  // 组件卸载时中止未完成的请求
  useEffect(() => () => abortRef.current?.abort(), []);

  const send = useCallback(
    async (text: string) => {
      const content = text.trim();
      if (!content || abortRef.current) return; // 空消息或正在生成时忽略

      const userMsg: ChatMessage = { id: uid(), role: "user", content };
      const aiId = uid();
      const history = [...messages, userMsg].map(({ role, content }) => ({ role, content }));

      const ctrl = new AbortController();
      abortRef.current = ctrl;
      setLoading(true);
      setMessages((prev) => [...prev, userMsg, { id: aiId, role: "assistant", content: "" }]);

      const patch = (fn: (m: ChatMessage) => ChatMessage) =>
        setMessages((prev) => prev.map((m) => (m.id === aiId ? fn(m) : m)));

      try {
        for await (const chunk of service.stream(history, ctrl.signal)) {
          patch((m) => ({ ...m, content: m.content + chunk }));
        }
      } catch (e) {
        if (!ctrl.signal.aborted) {
          patch((m) => ({ ...m, error: e instanceof Error ? e.message : "未知错误" }));
        }
      } finally {
        abortRef.current = null;
        setLoading(false);
      }
    },
    [messages, service],
  );

  const stop = useCallback(() => abortRef.current?.abort(), []);

  return { messages, loading, send, stop };
}