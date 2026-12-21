from langchain.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import START, MessagesState, StateGraph

from app.llm import get_llm

llm = get_llm()
SYSTEM = SystemMessage("你是一个友好的助手，回答简洁。")


def call_model(state: MessagesState):
    # state["messages"] 是这个会话到目前为止的全部历史
    resp = llm.invoke([SYSTEM, *state["messages"]])
    return {"messages": [resp]}  # 返回的消息会被自动追加到历史里


builder = StateGraph(MessagesState)
builder.add_node("model", call_model)
builder.add_edge(START, "model")
graph = builder.compile(checkpointer=InMemorySaver())


def chat(thread_id: str, text: str) -> str:
    config = {"configurable": {"thread_id": thread_id}}
    result = graph.invoke({"messages": [HumanMessage(text)]}, config)
    return result["messages"][-1].content


print(chat("user-A", "我叫小明"))
print(chat("user-B", "我叫小红"))
print(chat("user-A", "我叫什么名字？"))   # 应答：小明
print(chat("user-B", "我叫什么名字？"))   # 应答：小红