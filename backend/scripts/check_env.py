from openai import AuthenticationError, NotFoundError, APIConnectionError
from app.llm import get_llm

# 定义主函数，用于检查大模型 API 是否正常工作
def main() -> None:
    # 创建模型对象，并临时设置最大输出 Token 数和随机性
    llm = get_llm(max_tokens=20, temperature=0)

    try:
        # 向模型发送测试请求，并获取模型回复
        resp = llm.invoke("只回复两个字母：ok")

    # 捕获 API 密钥无效或过期的异常
    except AuthenticationError:
        print("❌ API Key 无效或已过期")

    # 捕获模型名称不存在或请求资源未找到的异常
    except NotFoundError:
        print("❌ 模型名不存在，请检查 .env 里的模型名")

    # 捕获 API 服务连接失败的异常
    except APIConnectionError:
        print("❌ 连不上服务，请检查 base_url 或网络")

    # 捕获其他未单独处理的异常
    except Exception as e:
        print(f"❌ 其他错误：{type(e).__name__}: {e}")

    else:
        # 没有发生异常，说明请求成功，输出模型回复
        print("✅ 可用，模型回复：", resp.content)


# 判断当前文件是否作为主程序直接运行
if __name__ == "__main__":
    main()
