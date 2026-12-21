import logging
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from .agent.llm import LLMClient
from .agent.react import ReActAgent
from .config import get_settings
from .memory.in_memory import InMemoryStore
from .tools.base import ToolRegistry
from .tools.builtin import default_tools

logging.basicConfig(level=logging.INFO)

# ---------- 组装依赖（唯一"知道所有具体实现"的地方） ----------
settings = get_settings()

memory = InMemoryStore(settings.memory_max_messages, settings.memory_max_sessions)

registry = ToolRegistry(timeout=settings.tool_timeout)
for tool in default_tools():
    registry.register(tool)

llm = LLMClient(
    api_key=settings.llm_api_key,
    model=settings.llm_model,
    base_url=settings.llm_base_url,
    timeout=settings.llm_timeout,
)
agent = ReActAgent(llm, registry, memory, max_steps=settings.max_steps)

# ---------- HTTP 接口 ----------
app = FastAPI(title="Agent Backend")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    # 长度限制：挡住空消息和超大请求
    session_id: str = Field(min_length=1, max_length=64)
    message: str = Field(min_length=1, max_length=8000)


@app.post("/chat")
async def chat(req: ChatRequest) -> StreamingResponse:
    """发送一条消息，以 SSE 流式返回 agent 的事件。历史由后端按 session_id 维护。"""

    async def event_stream() -> AsyncIterator[str]:
        async for event in agent.run(req.session_id, req.message.strip()):
            yield event.to_sse()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},  # 禁止代理缓冲
    )


@app.delete("/sessions/{session_id}", status_code=204)
async def clear_session(session_id: str) -> None:
    """清空某个会话的记忆（"新对话"功能会用到）"""
    await memory.clear(session_id)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}