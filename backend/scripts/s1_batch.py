from app.llm import get_llm

llm = get_llm()

questions = ["什么是 LLM？", "什么是 Token？", "什么是 Prompt？"]
results = llm.batch(questions, config={"max_concurrency": 3})

for q, r in zip(questions, results):
    print(f"Q: {q}\nA: {r.content}\n")