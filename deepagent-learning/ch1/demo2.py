# 让deepagent做任务规划，必须提供一个比较复杂的任务
# 注意，0.7版本以后的deepagent，默认是不开启任务规划的。
from dotenv import load_dotenv
from langchain.agents.middleware import TodoListMiddleware

load_dotenv(override=True)

from deepagents import create_deep_agent
from langchain_openai import ChatOpenAI


model = ChatOpenAI(
    # model="lfm3:1.7b", #不会拆分
    # model="gemma4:12b", # 不会拆分或者拆分的不好
    # model="bzwear/gemma-prism:v2-q4", #ok，会拆分
    model="qwen3.5:9b",
    api_key="ollama",
    base_url="http://localhost:11434/v1"
)

deep_agent = create_deep_agent(
    model=model,
    tools=[],
    system_prompt="你是一个非常友好的ai助手",
    middleware=[TodoListMiddleware(system_prompt="你是一个善于拆分任务的助手，对应任何任务都会进行拆分。")], #开启任务规划
)


res = deep_agent.invoke({"messages":[{"role":"user","content":"帮我调研 Langchain 的技术架构，对比3个竞品，写一份300字的分析报告"}]})
print(res["messages"][-1])

