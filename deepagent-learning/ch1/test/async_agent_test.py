from dotenv import load_dotenv
load_dotenv(override=True)
import os
from deepagents import create_deep_agent, SubAgent, AsyncSubAgent
from langchain.agents.middleware import TodoListMiddleware

# 导出的图变量名，需与 langgraph.json 中冒号后的名称一致
deep_agent = create_deep_agent(
    model="ollama:bzwear/gemma-prism:v2-q4",
    system_prompt="你是一个非常得力的ai助手",
)

res = deep_agent.invoke({
    "messages": [{"role": "user", "content": "帮我调研 DeepAgents 的技术架构，对比3个竞品，写一份300字的分析报告"}]
})
print(res["messages"][-1])


