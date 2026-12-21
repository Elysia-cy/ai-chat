import logging
from typing import AsyncIterator

from ..memory.base import Memory
from ..tools.base import ToolRegistry
from .events import Event
from .llm import AssistantTurn, LLMClient, TextDelta

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "你是一个乐于助人的助手。需要精确计算、获取当前时间等信息时，请调用工具，不要凭空猜测。"
    "拿到足够信息后，直接用清晰简洁的中文回答。"
)


class ReActAgent:
    def __init__(
        self,
        llm: LLMClient,
        tools: ToolRegistry,
        memory: Memory,
        max_steps: int,
        system_prompt: str = SYSTEM_PROMPT,
    ):
        self._llm = llm
        self._tools = tools
        self._memory = memory
        self._max_steps = max_steps
        self._system_prompt = system_prompt
        self._running: set[str] = set()  # 正在处理中的会话，防止同一会话并发写乱历史

    async def run(self, session_id: str, user_input: str) -> AsyncIterator[Event]:
        """处理一条用户消息，流式产出事件。所有异常都在这里被兜住，转成 error 事件。"""
        if session_id in self._running:
            yield Event("error", {"message": "上一条消息还在处理中，请稍候"})
            return

        self._running.add(session_id)
        try:
            async for event in self._loop(session_id, user_input):
                yield event
        except Exception:
            # 详细错误只写日志，不暴露给前端（避免泄露内部信息）
            logger.exception("agent 运行失败 session=%s", session_id)
            yield Event("error", {"message": "服务内部错误，请稍后重试"})
        finally:
            # 客户端断开时生成器被关闭，同样会执行到这里，保证不会"锁死"会话
            self._running.discard(session_id)

    async def _loop(self, session_id: str, user_input: str) -> AsyncIterator[Event]:
        history = await self._memory.get(session_id)

        # turn：本轮新增的消息。只有整轮成功才写入记忆，
        # 这样失败/中断不会留下"有 tool_calls 却没有 tool 结果"的残缺历史。
        turn: list[dict] = [{"role": "user", "content": user_input}]
        messages = [{"role": "system", "content": self._system_prompt}, *history, *turn]

        for _ in range(self._max_steps):
            # 1) 思考：调用模型，文本边收边推给前端
            assistant: AssistantTurn | None = None
            async for item in self._llm.stream(messages, self._tools.schemas()):
                if isinstance(item, TextDelta):
                    yield Event("text", {"delta": item.text})
                else:
                    assistant = item

            if assistant is None:  # 理论上不会发生，防御一下
                raise RuntimeError("LLM 没有返回完整结果")

            msg = assistant.to_message()
            messages.append(msg)
            turn.append(msg)

            # 2) 没有工具调用 → 得到最终答案，保存记忆并结束
            if not assistant.tool_calls:
                await self._memory.append(session_id, turn)
                yield Event("done")
                return

            # 3) 行动 + 观察：执行工具，把结果放回上下文，进入下一轮思考
            for call in assistant.tool_calls:
                yield Event("tool_call", {"id": call.id, "name": call.name, "arguments": call.arguments})
                result = await self._tools.execute(call.name, call.arguments)
                yield Event("tool_result", {"id": call.id, "name": call.name, "result": result})

                tool_msg = {"role": "tool", "tool_call_id": call.id, "content": result}
                messages.append(tool_msg)
                turn.append(tool_msg)

        # 循环用尽仍未得出答案：本轮不入记忆，提示前端
        yield Event("error", {"message": f"超过最大推理步数（{self._max_steps}），已中止"})