from dataclasses import dataclass, field
from typing import Any, AsyncIterator

from openai import AsyncOpenAI

# 定义logger实例
logger = logging.getLogger(__name__)

@dataclass
class TextDelta:
    """流式输出中的一个文本片段"""
    text: str


@dataclass
class ToolCall:
    id: str
    name: str
    arguments: str  # 模型给的原始 JSON 字符串，解析和校验交给工具层


@dataclass
class AssistantTurn:
    """模型一次完整回复：文本 + 可能的工具调用"""
    content: str
    tool_calls: list[ToolCall] = field(default_factory=list)

    def to_message(self) -> dict[str, Any]:
        """转成可放回对话历史的消息格式"""
        msg: dict[str, Any] = {"role": "assistant", "content": self.content or None}
        if self.tool_calls:
            msg["tool_calls"] = [
                {
                    "id": c.id,
                    "type": "function",
                    "function": {"name": c.name, "arguments": c.arguments},
                }
                for c in self.tool_calls
            ]
        return msg


class LLMClient:
    """LLM 调用封装。以后换厂商/协议只需要改这个文件。"""

    def __init__(self, api_key: str, model: str, base_url: str | None, timeout: float):
        # max_retries：SDK 内置对网络抖动、429、5xx 的自动重试
        self._client = AsyncOpenAI(
            api_key=api_key, base_url=base_url, timeout=timeout, max_retries=2
        )
        self._model = model

    async def stream(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> AsyncIterator[TextDelta | AssistantTurn]:
        """流式调用：边收边 yield TextDelta，最后 yield 一个完整的 AssistantTurn。"""
        kwargs: dict[str, Any] = {"model": self._model, "messages": messages, "stream": True}
        if tools:
            kwargs["tools"] = tools

        stream = await self._client.chat.completions.create(**kwargs)

        text_parts: list[str] = []
        # 工具调用在流中是分片到达的，按 index 拼装 id / name / arguments
        calls: dict[int, ToolCall] = {}

        async for chunk in stream:

            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta

            if delta.content:
                text_parts.append(delta.content)
                yield TextDelta(delta.content)

            for tc in delta.tool_calls or []:
                call = calls.setdefault(tc.index, ToolCall(id="", name="", arguments=""))
                if tc.id:
                    call.id = tc.id
                if tc.function:
                    if tc.function.name:
                        call.name += tc.function.name
                    if tc.function.arguments:
                        call.arguments += tc.function.arguments

        yield AssistantTurn(
            content="".join(text_parts),
            tool_calls=[calls[i] for i in sorted(calls)],
        )