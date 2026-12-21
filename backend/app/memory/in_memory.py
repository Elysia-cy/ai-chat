from collections import OrderedDict

from .base import Memory, Message


class InMemoryStore(Memory):
    """进程内存实现。重启即丢失，多进程部署时不共享，仅用于开发/单机。

    做了两个防护，避免内存无限增长：
    1. 每个会话最多保留 max_messages 条
    2. 最多保留 max_sessions 个会话，超出淘汰最久未使用的
    """

    def __init__(self, max_messages: int = 40, max_sessions: int = 1000):
        self._data: OrderedDict[str, list[Message]] = OrderedDict()
        self._max_messages = max_messages
        self._max_sessions = max_sessions

    async def get(self, session_id: str) -> list[Message]:
        msgs = self._data.get(session_id)
        if msgs is None:
            return []
        self._data.move_to_end(session_id)  # 标记为最近使用

        window = msgs[-self._max_messages :]
        # 关键：截断后第一条必须是 user 消息。
        # 否则可能出现开头是 tool 结果、却找不到对应的 tool_calls，API 会直接报错。
        start = next((i for i, m in enumerate(window) if m["role"] == "user"), len(window))
        return window[start:]

    async def append(self, session_id: str, messages: list[Message]) -> None:
        msgs = self._data.setdefault(session_id, [])
        msgs.extend(messages)
        del msgs[: -self._max_messages]  # 只保留最近 N 条
        self._data.move_to_end(session_id)
        while len(self._data) > self._max_sessions:
            self._data.popitem(last=False)  # 淘汰最久未使用的会话

    async def clear(self, session_id: str) -> None:
        self._data.pop(session_id, None)