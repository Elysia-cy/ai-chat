from pydantic import BaseModel, Field, ValidationError
from typing import Optional

from langchain_core.prompts import ChatPromptTemplate

from app.llm import get_llm

class JobInfo(BaseModel):
    job_title : str = Field(description="岗位名称")
    salary : str = Field(min_length=2, description="岗位薪资")
    location : Optional[str] = Field(default=None, description="工作地点")
    skills : list[str] = Field(description="技能要求列表")

prompt = ChatPromptTemplate.from_messages([
    ("system", "从用户给的文字中提取岗位信息，不要编造文字里没有的内容。"),
    ("human", "{text}"),
])

sturctured_llm = get_llm().with_structured_output(JobInfo)

chain = prompt | sturctured_llm

texts = [
    """某科技公司招聘 Python 后端开发实习生，薪资 150-200 元/天，工作地点为杭州滨江区。
    要求掌握 Python、MySQL、Redis，了解 Django 或 FastAPI 框架，有良好的编程基础。""",

    "招聘 Java 开发工程师，要求熟悉 Java、Spring Boot 和 MySQL，有团队协作能力。",

    """急招！！后端开发，最好会python！！！地点上海浦东，
    薪资面议，懂点mysql、redis就行，最好有fastapi经验，能尽快到岗，其他面议！！！"""
]

for text in texts:
    try:
        resp = chain.invoke({"text": text})
        print(f"✅ {text} -> {resp}")

    except ValidationError as e:
        print("⚠️ 格式校验失败：", text, "->", e.errors()[0]["msg"])
        
    except Exception as e:
        print("❌ 调用失败：", text, "->", f"{type(e).__name__}: {e}")