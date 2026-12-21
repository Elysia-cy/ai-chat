from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """所有配置集中在此，从环境变量或 backend/.env 读取。缺少必填项会在启动时直接报错。"""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    llm_api_key: str                    # 必填
    llm_base_url: str | None = None     # 兼容 OpenAI 协议的其他服务地址
    llm_model: str = "gpt-4o-mini"
    llm_timeout: float = 60.0           # 单次 LLM 请求超时（秒）

    max_steps: int = 6                  # ReAct 最大循环次数，防止模型死循环
    tool_timeout: float = 15.0          # 单个工具执行超时（秒）
    memory_max_messages: int = 40       # 每个会话保留的最大消息数
    memory_max_sessions: int = 1000     # 最多同时保留的会话数

    cors_origins: list[str] = ["http://localhost:3000"]


def get_settings() -> Settings:
    return Settings()