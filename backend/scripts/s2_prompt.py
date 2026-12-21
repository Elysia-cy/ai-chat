from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.llm import get_llm

prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个翻译助手，把用户的内容翻译成{language}，只输出译文。"),
    ("human", "{text}"),
])

# 先看看模板填值后长什么样（不调用模型）
filled = prompt.invoke({"language": "英文", "text": "今天天气不错"})
print(type(filled))
print(filled.to_messages())

# 管道：模板 -> 模型 -> 解析成字符串
chain = prompt | get_llm(temperature=0) | StrOutputParser()

print(chain.invoke({"language": "英文", "text": "今天天气不错"}))
print(chain.invoke({"language": "日文", "text": "今天天气不错"}))