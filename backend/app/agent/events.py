import json
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Event:
    """Agent 对外输出的事件，通过 SSE 推给前端。

    type 取值：
      text        {"delta": "..."}              模型输出的文本片段
      tool_call   {"id","name","arguments"}     模型决定调用某个工具
      tool_result {"id","name","result"}        工具返回的结果
      error       {"message": "..."}            出错（流随后结束）
      done        {}                            本轮正常结束
    """

    type: str
    data: dict[str, Any] = field(default_factory=dict)

    def to_sse(self) -> str:
        # SSE 格式：以 "data: " 开头，空行结尾
        payload = json.dumps({"type": self.type, "data": self.data}, ensure_ascii=False)
        return f"data: {payload}\n\n"