from langchain.messages import AIMessage, HumanMessage, SystemMessage

from app.llm import get_llm

llm = get_llm()
system = SystemMessage("你是一个友好的助手，回答简洁。")
history = []  # 只存 Human 和 AI 消息，不存 system


def main() -> None:
    print("输入 q 退出")
    while True:
        text = input("\n你：").strip()
        if text.lower() in {"q", "quit", "exit"}:
            break
        if not text:
            continue

        history.append(HumanMessage(text))
        print("AI：", end="", flush=True)
        try:
            full = None
            for chunk in llm.stream([system, *history]):
                print(chunk.content, end="", flush=True)
                full = chunk if full is None else full + chunk
        except Exception as e:
            history.pop()  # 调用失败，把这条用户消息撤回，避免历史错乱
            print(f"\n[调用失败] {type(e).__name__}: {e}")
            continue

        history.append(AIMessage(full.content))
        print(f"\n[历史 {len(history)} 条]")


if __name__ == "__main__":
    main()