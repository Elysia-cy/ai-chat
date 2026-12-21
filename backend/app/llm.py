from langchain_openai import ChatOpenAI

from app.config import load_settings

# 创建大语言模型对象，支持通过 overrides 临时覆盖默认参数
def get_llm(**overrides) -> ChatOpenAI:
    """创建模型对象。需要临时改参数时传 overrides，如 get_llm(temperature=0)。"""

    # 加载项目配置
    s = load_settings()

    # 将配置文件中的参数整理成字典
    params = dict(
        model=s.model,                 # 模型名称
        api_key=s.api_key,             # API 密钥
        base_url=s.base_url,           # API 请求地址
        temperature=s.temperature,     # 控制模型输出的随机性
        timeout=s.timeout,             # 单次请求超时时间（秒）
        max_retries=s.max_retries,     # 请求失败后的最大重试次数
    )

    # 使用临时传入的参数覆盖默认配置
    params.update(overrides)

    # 根据最终参数创建并返回大语言模型对象
    return ChatOpenAI(**params)