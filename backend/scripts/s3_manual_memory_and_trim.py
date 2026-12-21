from langchain.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.messages import trim_messages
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

        trimmed = trim_messages(
            [system, *history],
            max_tokens=5,          # 这里配合 token_counter=len，含义是"最多 5 条消息"
            token_counter=len,     # 用消息条数计数，最简单，不涉及 token 计算
            strategy="last",       # 保留最近的
            start_on="human",      # 裁剪后第一条非 system 消息必须是用户消息
            include_system=True,   # 保留 system
        )
        
        print("AI：", end="", flush=True)
        try:
            full = None
            for chunk in llm.stream(trimmed):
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
