from dotenv import load_dotenv
load_dotenv(override=True)

import os
from deepagents import create_deep_agent
from langchain_openai import ChatOpenAI

ollama_host_openai = os.getenv("OLLAMA_HOST_OPENAI") # ok,这个网址已经配置到系统环境变量
print(ollama_host_openai)
model = ChatOpenAI(
    model="lfm3:1.7b",
    api_key="ollama",
    base_url=ollama_host_openai
)


def get_weather(city: str):
    """
    查询天气信息

    Args:
        city : 具体的城市，如:北京等等

    Returns:
         返回城市的天气

    """

    # return f"{city}天气晴朗，万里无云"
    return f"{city}多云，有大到暴雨"

deep_agent = create_deep_agent(
    model=model,
    tools=[get_weather],
    system_prompt="你是一个非常友好的ai助手"
)

res = deep_agent.invoke({"messages":[{"role":"user","content":"上海今天天气如何？"}]})
print(res["messages"][-1])
