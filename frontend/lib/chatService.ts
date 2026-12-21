import type { ChatMessage } from "./types";

export type ChatInput = Pick<ChatMessage, "role" | "content">;

/** 前端与后端之间唯一的契约：传入历史消息，流式返回文本片段 */
export interface ChatService {
  stream(messages: ChatInput[], signal: AbortSignal): AsyncGenerator<string>;
}

/** 本地模拟，后端没好之前用于开发界面 */
export const mockChatService: ChatService = {
  async *stream(messages, signal) {
    const last = messages[messages.length - 1]?.content ?? "";
    const reply = `（模拟回复）你说的是：${last}`;
    for (const ch of reply) {
      await new Promise((r) => setTimeout(r, 40));
      if (signal.aborted) throw new DOMException("Aborted", "AbortError");
      yield ch;
    }
  },
};

/** 真实后端，协议以 GPT 给的方案为准，这里假设返回纯文本流 */
export function createHttpChatService(baseUrl: string): ChatService {
  return {
    async *stream(messages, signal) {
      const res = await fetch(`${baseUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages }),
        signal,
      });
      if (!res.ok || !res.body) throw new Error(`请求失败（${res.status}）`);

      const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
      try {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          if (value) yield value;
        }
      } finally {
        reader.releaseLock();
      }
    },
  };
}

const apiUrl = process.env.NEXT_PUBLIC_API_URL;
export const chatService: ChatService = apiUrl
  ? createHttpChatService(apiUrl)
  : mockChatService;