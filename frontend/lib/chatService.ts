import type { ChatMessage } from "./types";

export type ChatInput = Pick<ChatMessage, "role" | "content">;

/** 前端与后端之间唯一的契约：传入历史消息，流式返回文本片段 */
export interface ChatService {
  stream(messages: ChatInput[], signal: AbortSignal): AsyncGenerator<string>;
}

const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 8);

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

/** 真实后端：POST /chat，解析 SSE 事件流 */
export function createHttpChatService(baseUrl: string): ChatService {
  // 一个 service 实例对应一个会话；刷新页面即新会话，与前端消息列表保持一致
  const sessionId = uid();

  return {
    async *stream(messages, signal) {
      // 后端自己维护历史，所以只发最新一条
      const last = messages[messages.length - 1];
      const res = await fetch(`${baseUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message: last.content }),
        signal,
      });
      if (!res.ok || !res.body) throw new Error(`请求失败（${res.status}）`);

      const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = "";
      try {
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          buffer += value;
          // SSE 以空行分隔事件；最后一段可能不完整，留到下次拼接
          const frames = buffer.split("\n\n");
          buffer = frames.pop() ?? "";
          for (const frame of frames) {
            if (!frame.startsWith("data: ")) continue;
            const ev = JSON.parse(frame.slice(6));
            if (ev.type === "text") yield ev.data.delta as string;
            else if (ev.type === "error") throw new Error(ev.data.message);
            // tool_call / tool_result 暂时忽略，以后做工具调用卡片时在这里扩展
          }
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