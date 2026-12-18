from langchain_openai import ChatOpenAI

from app.config import load_settings


def get_llm(**overrides) -> ChatOpenAI:
    """创建模型对象。需要临时改参数时传 overrides，如 get_llm(temperature=0)。"""
    s = load_settings()
    params = dict(
        model=s.model,
        api_key=s.api_key,
        base_url=s.base_url,
        temperature=s.temperature,
        timeout=s.timeout,        # 单次请求超时，生产环境必须设
        max_retries=s.max_retries,  # 网络抖动时自动重试
    )
    params.update(overrides)
    return ChatOpenAI(**params)