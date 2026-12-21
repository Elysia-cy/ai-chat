from langchain.messages import HumanMessage, SystemMessage

from app.llm import get_llm

llm = get_llm()
system = SystemMessage("你是一个友好的助手，回答简洁。")


def main() -> None:
    print("输入 q 退出")
    while True:
        text = input("\n你：").strip()
        if text.lower() in {"q", "quit", "exit"}:
            break
        if not text:
            continue

        print("AI：", end="", flush=True)
        try:
            for chunk in llm.stream([system, HumanMessage(text)]):
                print(chunk.content, end="", flush=True)
        except Exception as e:
            print(f"\n[调用失败] {type(e).__name__}: {e}")
        print()


if __name__ == "__main__":
    main()