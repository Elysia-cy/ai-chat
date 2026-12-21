export type Role = "user" | "assistant";

export interface ChatMessage {
  id: string;
  role: Role;
  content: string;
  error?: string; // 该条消息生成失败时的错误信息
}