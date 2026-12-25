import os
from deepagents import AsyncSubAgent,create_deep_agent

deep_agent = create_deep_agent(
    model="ollama:bzwear/gemma-prism:v2-q4",
    system_prompt=(
             "你是一个异步子智能体演示demo中的监督代理 （父智能体）。"
             "当用户请求长时间运行的研究任务时，你必须立即将任务"
             "委托给名为researcher的异步子代理。"
             "调用start_async_task后，将task_id返回给用户并停止"
             "除非用户明确询问进度，否则不要调用check_async_task。"
             "如果用户要求修改后台任务，调用update_async_task。"
          ),
        subagents=[
            AsyncSubAgent(
                   name="researcher",
                   description=(
                         "用于任何长时间运行的后台研究或者异步演示任务。该代理在返回前故意休眠，以便观察异步行为"
                   ),
                   graph_id="researcher"
           )
       ]
)