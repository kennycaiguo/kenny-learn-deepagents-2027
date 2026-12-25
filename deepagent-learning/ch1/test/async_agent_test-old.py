from dotenv import load_dotenv
load_dotenv(override=True)
import os
from deepagents import create_deep_agent, SubAgent, AsyncSubAgent
from langchain.agents.middleware import TodoListMiddleware



async_sub_agent = AsyncSubAgent(
    name="async_sub_agent1",
    description="非常了解 DeepAgents 的技术架构，熟悉三个竞品，能够独立完成 DeepAgents 的技术架构调研",
    graph_id=None
)

deep_agent = create_deep_agent(
    model="ollama:bzwear/gemma-prism:v2-q4",
    # model="ollama:gemma4:12b", # ok
    system_prompt="你是一个非常得力的ai助手",
    subagents=[async_sub_agent],
    middleware=[TodoListMiddleware(system_prompt="你是一个善于拆分任务的助手，对应任何任务都会进行拆分。")], #开启任务规划
)

res = deep_agent.invoke({"messages":[{"role":"user","content":"帮我调研 DeepAgents 的技术架构，对比3个竞品，写一份300字的分析报告"}]})
print(res["messages"][-1])