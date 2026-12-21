import ast
import operator
from datetime import datetime
from zoneinfo import ZoneInfo

from .base import Tool

# ---------- 工具 1：当前时间 ----------

def get_current_time(timezone: str = "Asia/Shanghai") -> str:
    return datetime.now(ZoneInfo(timezone)).strftime("%Y-%m-%d %H:%M:%S %Z")


# ---------- 工具 2：计算器 ----------
# 不能直接 eval（有代码注入风险），这里用 ast 只放行四则运算等安全节点

_BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.USub: operator.neg, ast.UAdd: operator.pos}


def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("指数过大")  # 防止 9**9**9 之类耗尽 CPU
        return _BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval(node.operand))
    raise ValueError("不支持的表达式")


def calculator(expression: str) -> str:
    if len(expression) > 200:
        raise ValueError("表达式过长")
    return str(_eval(ast.parse(expression, mode="eval").body))


def default_tools() -> list[Tool]:
    """新增工具：在这里追加一个 Tool 即可，其他地方无需改动。"""
    return [
        Tool(
            name="get_current_time",
            description="获取当前日期和时间。",
            parameters={
                "type": "object",
                "properties": {
                    "timezone": {"type": "string", "description": "IANA 时区名，如 Asia/Shanghai"}
                },
            },
            func=get_current_time,
        ),
        Tool(
            name="calculator",
            description="计算数学表达式，支持 + - * / % **。需要精确计算时使用。",
            parameters={
                "type": "object",
                "properties": {"expression": {"type": "string", "description": "如 (3+4)*5"}},
                "required": ["expression"],
            },
            func=calculator,
        ),
    ]