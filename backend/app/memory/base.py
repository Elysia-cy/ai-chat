from abc import ABC, abstractmethod
from typing import Any

Message = dict[str, Any]  # OpenAI 格式的消息


class Memory(ABC):
    """记忆接口。以后换 Redis/数据库，实现这两个方法即可，Agent 不用改。"""

    @abstractmethod
    async def get(self, session_id: str) -> list[Message]:
        """取出某会话的历史消息"""

    @abstractmethod
    async def append(self, session_id: str, messages: list[Message]) -> None:
        """追加新消息"""