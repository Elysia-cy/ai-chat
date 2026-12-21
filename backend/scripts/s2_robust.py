from pydantic import BaseModel, Field, ValidationError
from langchain_core.prompts import ChatPromptTemplate

from app.llm import get_llm


class Order(BaseModel):
    customer: str = Field(description="客户姓名")
    product: str = Field(description="商品名称")
    quantity: int = Field(ge=1, description="购买数量，必须是正整数")


prompt = ChatPromptTemplate.from_messages([
    ("system", "从用户给的文字中提取订单信息，不要编造文字里没有的内容。"),
    ("human", "{text}"),
])

chain = prompt | get_llm(temperature=0).with_structured_output(Order)

samples = [
    "我是李雷，要两副耳机。",
    "我想买个东西，你们有货吗？",       # 信息严重缺失
    "张三订购 -5 个键盘",               # 数量不合法
]

for s in samples:
    try:
        r = chain.invoke({"text": s})
        print("✅", s, "->", r)
    except ValidationError as e:
        print("⚠️ 格式校验失败：", s, "->", e.errors()[0]["msg"])
    except Exception as e:
        print("❌ 调用失败：", s, "->", f"{type(e).__name__}: {e}")