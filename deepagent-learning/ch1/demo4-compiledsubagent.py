from dotenv import load_dotenv
load_dotenv(override=True)

from deepagents import create_deep_agent, CompiledSubAgent, SubAgent
from langchain.agents.middleware import TodoListMiddleware
from langchain.agents import create_agent

agent = create_agent(
    model="ollama:lfm3:1.7b",
    tools=[],
    system_prompt="你是一个非常了解 DeepAgents 的技术架构，熟悉三个竞品，能够独立完成 DeepAgents 的技术架构调研的ai助手"
)

# sub_agent1 = SubAgent(
#     name="sub_agent1",
#     description="非常了解 DeepAgents 的技术架构，熟悉三个竞品，能够独立完成 DeepAgents 的技术架构调研",
#     system_prompt="你是一个非常了解 DeepAgents 的技术架构，熟悉三个竞品，能够独立完成 DeepAgents 的技术架构调研的ai助手"
# )


sub_agent2= CompiledSubAgent(
    name="sub_agent2",
    description="非常了解 DeepAgents 的技术架构，熟悉三个竞品，能够独立完成 DeepAgents 的技术架构调研",
    runnable=agent
)

deep_agent = create_deep_agent(
    # model="ollama:bzwear/gemma-prism:v2-q4", # 不好
    # model="ollama:aisingapore/Gemma-SEA-LION-v4.5-E2B-IT:latest", # ok
    model="ollama:gemma4:12b", # ok
    system_prompt="你是一个非常得力的ai助手",
    # subagents=[sub_agent1,sub_agent2],
    subagents=[sub_agent2],
    middleware=[TodoListMiddleware(system_prompt="你是一个善于拆分任务的助手，对应任何任务都会进行拆分。")], #开启任务规划
)

res = deep_agent.invoke({"messages":[{"role":"user","content":"帮我调研 DeepAgents 的技术架构，对比3个竞品，写一份300字的分析报告"}]})
print(res)