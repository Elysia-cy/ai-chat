from app.llm import get_llm

llm = get_llm()

for chunk in llm.stream("写一首关于程序员加班的四行小诗。"):
    print(chunk.content, end="", flush=True)
print()