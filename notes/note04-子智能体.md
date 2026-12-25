## 1.为什么要拆分父子智能体

![image-20261224111226532](./note04-子智能体.assets/image-20261224111226532.png)

## 2.为什么需要子智能体？

![image-20261224112033624](./note04-子智能体.assets/image-20261224112033624.png)

## 3.子智能体的创建方式

### 3.1.字典形式创建子智能体

![image-20261224112940338](./note04-子智能体.assets/image-20261224112940338.png)

### 3.2.使用预编译子智能体

![image-20261224120637010](./note04-子智能体.assets/image-20261224120637010.png)

### 3.3.使用默认子智能体

####       禁用方式

### 3.4.异步子智能体

![image-20261224135248723](./note04-子智能体.assets/image-20261224135248723.png)

####      交互方式

​            ![image-20261224135329282](./note04-子智能体.assets/image-20261224135329282.png)

####      ![image-20261224135604408](./note04-子智能体.assets/image-20261224135604408.png)

#### 代码演示

#### 先来学习用langgraph把一个文件作为服务运行

#### 1.新建一个test文件夹，里面新建一个.env文件，然后新建一个langgraph.json文件，内容如下

```
{
  "dependencies":["./"],
  "graphs":{
     "async_agent_test": "./async_agent_test.py:graph"
   },
  "env": "./.env"
}
```

#### 注意，如果使用上面的配置，如果你的py文件里面没有graph对象，是会抛异常的因为找不到graph变量，如果你使用deepAgent需要使用下面的配置

```
{
  "dependencies":["./"],
  "graphs":{
     "async_agent_test": "./async_agent_test.py:deep_agent"
   },
  "env": "./.env"
}
```

##### 

#### 2.然后创建在test文件夹里面async_agent_test.py文件，内容如下

```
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

# 导出的图变量名，需与 langgraph.json 中冒号后的名称一致
deep_agent = create_deep_agent(
    model="ollama:bzwear/gemma-prism:v2-q4",
    system_prompt="你是一个非常得力的ai助手",
    subagents=[async_sub_agent],
    middleware=[TodoListMiddleware(system_prompt="你是一个善于拆分任务的助手，对应任何任务都会进行拆分。")],
)

# 仅在直接运行此脚本时执行测试，langgraph dev 加载时会自动跳过
if __name__ == "__main__":
    res = deep_agent.invoke({
        "messages": [{"role": "user", "content": "帮我调研 DeepAgents 的技术架构，对比3个竞品，写一份300字的分析报告"}]
    })
    print(res["messages"][-1])

```



##### 注意：需要把调用deep_agent的代码放到if __name__ == "__main__":下面，否则程序老是崩溃

#### 3.然后我们安装langgraph-cli和langgraph-api,会安装一大堆东西

```
pip install langgraph-cli
pip install -U "langgraph-cli[inmem]"
```

#### 4.然后就可以使用下面的命令来启动服务，注意，使用本地大模型的话，需要确保ollama服务正常运行

```
langgraph dev 
```

### 运行成功后，会打开langsmith

![image-20261225121804678](./note04-子智能体.assets/image-20261225121804678.png)

#### 成功是成功了，但是你会发现chat功能是灰的，我们修改一下代码,先不使用异步agent

```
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



```

#### 重启项目，发现可以进入chat界面了

### 然后我们来做另外一个案例

#### 1.新建一个async-sub-agent-demo文件夹，在里面添加一个.env文件和一个langgraph.json文件，内容如下

```
{
  "dependencies":["./"],
  "graphs":{
     "supervisor": "./supervisor.py:deep_agent",
     "researcher": "./researcher.py:graph"
   },
  "env": "./.env"
}
```



#### 2.researcher.py的内容如下

![image-20261225144727646](./note04-子智能体.assets/image-20261225144727646.png)



```扩展：
import asyncio

from langgraph.graph import END,START,MessagesState,StateGraph

async def slow_research(state:MessagesState):
   last_human = state["messages"][-1].content if state["messages"] else "No task provided"
   await asyncio.sleep(30)
   return {
      "messages":[
          {
            "role":"ai",
            "content":(
              "[在30秒后完成]\\n"
              f"最新任务：{last_human}\\n"
            )
          }
      ]
   }
builder = StateGraph(MessagesState)
builder.add_node("slow_research",slow_research)
builder.add_edge(START,"slow_research")
builder.add_edge("slow_research",END)

graph = builder.compile()

```

#### 3.supervisor.py的内容如下

```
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
```

#### 4. ./.env文件的内容就是一些langsmith的环境变量

#### 5.然后进入这个文件夹，输入：langgraph dev运行项目

![image-20261225153605995](./note04-子智能体.assets/image-20261225153605995.png)

#### 6.项目成功启动，会自动打开langsmith，然后在graph选项卡里面可以点击右边的小箭头弹出下拉菜单，里面就有2个graph

![image-20261225153744507](./note04-子智能体.assets/image-20261225153744507.png)

#### 注意，如果你使用python11版本，你会发现supervisor没有chat界面，这个显然不是我们想要的。所以最好还是使用python3.13版本，此时两个对象都有chat界面





## 扩展

LangGraph 详解系列1.6: Deployment： https://zhuanlan.zhihu.com/p/1960276044222292476
