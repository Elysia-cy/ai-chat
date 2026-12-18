from openai import AuthenticationError, NotFoundError, APIConnectionError

from app.llm import get_llm


def main() -> None:
    llm = get_llm(max_tokens=20, temperature=0)
    try:
        resp = llm.invoke("只回复两个字母：ok")
    except AuthenticationError:
        print("❌ API Key 无效或已过期")
    except NotFoundError:
        print("❌ 模型名不存在，请检查 .env 里的模型名")
    except APIConnectionError:
        print("❌ 连不上服务，请检查 base_url 或网络")
    except Exception as e:
        print(f"❌ 其他错误：{type(e).__name__}: {e}")
    else:
        print("✅ 可用，模型回复：", resp.content)


if __name__ == "__main__":
    main()