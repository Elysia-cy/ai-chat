from langchain.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.llm import get_llm

llm = get_llm()
KEEP_RECENT = 4      # 保留最近 4 条原文
SUMMARIZE_AT = 8     # 历史超过 8 条就触发摘要

summary_chain = (
    ChatPromptTemplate.from_messages([
        ("system", "把下面的对话压缩成简短摘要，保留人名、偏好、关键事实和未完成的事项。"),
        ("human", "已有摘要：{old_summary}\n\n新增对话：\n{dialogue}"),
    ])
    | get_llm(temperature=0)
    | StrOutputParser()
)


def to_text(msgs) -> str:
    return "\n".join(
        f"{'用户' if isinstance(m, HumanMessage) else 'AI'}：{m.content}" for m in msgs
    )


summary = ""
history = []


def build_input() -> list:
    sys_text = "你是一个友好的助手，回答简洁。"
    if summary:
        sys_text += f"\n\n之前对话的摘要：{summary}"
    return [SystemMessage(sys_text), *history]


def maybe_summarize() -> None:
    global summary, history
    if len(history) <= SUMMARIZE_AT:
        return
    old, history = history[:-KEEP_RECENT], history[-KEEP_RECENT:]
    summary = summary_chain.invoke({"old_summary": summary or "无", "dialogue": to_text(old)})
    print(f"\n[已摘要] {summary}")


def main() -> None:
    global history
    print("输入 q 退出")
    while True:
        text = input("\n你：").strip()
        if text.lower() in {"q", "quit", "exit"}:
            break
        if not text:
            continue
        history.append(HumanMessage(text))
        try:
            resp = llm.invoke(build_input())
        except Exception as e:
            history.pop()
            print(f"[调用失败] {type(e).__name__}: {e}")
            continue
        history.append(AIMessage(resp.content))
        print("AI：", resp.content)
        maybe_summarize()


if __name__ == "__main__":
    main()