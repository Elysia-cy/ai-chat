from langchain.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.messages import trim_messages

system = SystemMessage("你是助手")
history = []
for i in range(1, 7):
    history.append(HumanMessage(f"第{i}个问题"))
    history.append(AIMessage(f"第{i}个回答"))

trimmed = trim_messages(
    [system, *history],
    max_tokens=5,          # 这里配合 token_counter=len，含义是"最多 5 条消息"
    token_counter=len,     # 用消息条数计数，最简单，不涉及 token 计算
    strategy="last",       # 保留最近的
    start_on="human",      # 裁剪后第一条非 system 消息必须是用户消息
    include_system=True,   # 保留 system
)

for m in trimmed:
    print(type(m).__name__, m.content)