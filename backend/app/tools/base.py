import asyncio
import inspect
import json
from dataclasses import dataclass
from typing import Any, Callable

MAX_RESULT_CHARS = 4000  # 工具结果过长会撑爆上下文，统一截断


@dataclass(frozen=True)
class Tool:
    name: str
    description: str          # 写给模型看的，决定它何时调用这个工具
    parameters: dict[str, Any]  # JSON Schema，描述参数
    func: Callable[..., Any]    # 普通函数或 async 函数均可

    def schema(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


class ToolRegistry:
    """工具注册表：负责登记工具、导出给模型的 schema、安全地执行工具。"""

    def __init__(self, timeout: float):
        self._tools: dict[str, Tool] = {}
        self._timeout = timeout

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"工具重名：{tool.name}")
        self._tools[tool.name] = tool

    def schemas(self) -> list[dict[str, Any]]:
        return [t.schema() for t in self._tools.values()]

    async def execute(self, name: str, raw_args: str) -> str:
        """执行工具，永远返回字符串，不抛异常。

        失败信息也作为"观察结果"返回给模型，让它有机会自我纠正（比如参数写错后重试），
        而不是让整个请求崩掉。
        """
        tool = self._tools.get(name)
        if tool is None:
            return f"错误：不存在名为 {name} 的工具"

        try:
            args = json.loads(raw_args or "{}")
            if not isinstance(args, dict):
                raise ValueError
        except ValueError:
            return "错误：工具参数必须是合法的 JSON 对象"

        try:
            if inspect.iscoroutinefunction(tool.func):
                coro = tool.func(**args)
            else:
                # 同步函数放进线程，避免阻塞事件循环
                coro = asyncio.to_thread(tool.func, **args)
            result = await asyncio.wait_for(coro, timeout=self._timeout)
        except asyncio.TimeoutError:
            return f"错误：工具执行超过 {self._timeout} 秒"
        except Exception as e:  # 工具内部任何错误都转成文本交给模型
            return f"工具执行出错：{e}"

        text = str(result)
        return text if len(text) <= MAX_RESULT_CHARS else text[:MAX_RESULT_CHARS] + "…(已截断)"