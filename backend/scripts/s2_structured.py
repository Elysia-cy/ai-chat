from typing import Optional

from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate

from app.llm import get_llm


class Order(BaseModel):
    """从文本中提取的订单信息"""
    customer: str = Field(description="客户姓名")
    product: str = Field(description="商品名称")
    quantity: int = Field(description="购买数量")
    address: Optional[str] = Field(default=None, description="收货地址，没提到则为空")


prompt = ChatPromptTemplate.from_messages([
    ("system", "从用户给的文字中提取订单信息，不要编造文字里没有的内容。"),
    ("human", "{text}"),
])

structured_llm = get_llm(temperature=0).with_structured_output(Order)
chain = prompt | structured_llm

text = "我是王芳，帮我订3台小米风扇，送到杭州市西湖区文三路100号。"
result = chain.invoke({"text": text})

print(type(result))
print(result)
print(result.customer, result.quantity + 1)  # quantity 是真正的 int，可以直接运算