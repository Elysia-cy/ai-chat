from langchain.messages import HumanMessage, SystemMessage
from app.llm import get_llm

llm = get_llm()

messages = [
    SystemMessage("你是一个简洁的技术助教，回答不超过三句话。"),
    HumanMessage("用一句话解释什么是 token。"),
]

resp = llm.invoke(messages)

print("返回类型：", type(resp))
print("回答：", resp.content)
print("token 用量：", resp.usage_metadata)
print("元信息：", resp.response_metadata)