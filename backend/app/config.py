import os
from dataclasses import dataclass

from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

# 定义配置类，用于统一保存项目所需的配置参数
# frozen=True 表示配置对象创建后不可修改
@dataclass(frozen=True)
class Settings:
    api_key: str              # API 密钥
    base_url: str             # API 请求地址
    model: str                # 使用的模型名称
    temperature: float = 0.7  # 控制模型输出的随机性
    timeout: float = 60.0     # API 请求超时时间（秒）
    max_retries: int = 2      # 请求失败后的最大重试次数

# 获取指定的环境变量，如果不存在或为空则抛出异常
def _require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"缺少环境变量 {name}，请检查 .env")
    return value


# 加载项目配置，并返回一个 Settings 配置对象
def load_settings() -> Settings:
    return Settings(
        api_key=_require("API_KEY"),  # 获取 API 密钥，必须配置
        base_url=os.getenv("BASE_URL", "https://api.deepseek.com"),  # 获取 API 地址，未配置时使用默认地址
        model=_require("MODEL"),  # 获取模型名称，必须配置
    )
