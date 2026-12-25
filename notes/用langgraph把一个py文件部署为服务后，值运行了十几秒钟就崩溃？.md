## 1.问题初步诊断

LangGraph 服务在启动后运行十几秒便崩溃，通常是因为**初始化外部连接超时、端口被占用、或在导入模块时执行了阻塞/报错的顶层代码**。

结合你最近在本地调试 `langgraph dev`（`local_dev` 模式）时遇到的经验，可以从以下四个最常见的原因排查：

1. 外部依赖连接失败或超时（最常见）

LangGraph 服务启动时会加载你的 Python 文件并初始化图（Graph）。如果代码在顶层（Global Scope）连接了数据库、Redis、向量库或本地大模型（如 Ollama），连接超时（通常默认 10~15 秒）会直接导致进程退出。

- **检查点**：确认本地依赖的服务（如 Ollama、PostgreSQL、Docker 容器等）是否已正常启动，且没有触发 `[WinError 10061] 目标计算机积极拒绝` 或连接超时。
- **网络代理**：如果模型请求需要走代理或特定 `base_url`，环境变量（`.env`）未正确加载也会导致初始化卡死后崩溃。
- Python 文件顶层存在阻塞或测试代码

当使用 `langgraph dev` 或 `langgraph up` 部署时，框架会 `import` 你的 `.py` 文件来读取编译好的 `graph` 对象。

- **检查点**：确保你的测试调用代码（例如 `graph.invoke(...)` 或 `asyncio.run(...)`）**没有**直接写在文件最外层。
- **正确做法**：将所有本地测试逻辑放入 `if __name__ == "__main__":` 块中，防止服务加载文件时误执行耗时任务并触发异常退出。
- 异步事件循环冲突（Async Loop Conflict）

如果你在代码中使用了 `async` 定义节点或图，但在文件加载阶段手动调用了 `asyncio.run()` 或 `loop.run_until_complete()`，会与 Uvicorn / LangGraph API 自带的事件循环发生冲突，导致启动几秒后报错退出。

- **解决方式**：导出图对象时保持纯粹（如 `graph = workflow.compile()`），不要在模块导入阶段手动驱动异步事件循环。
- 内存溢出或端口冲突

- **Docker 内存限制**：如果是用 `langgraph up`（基于 Docker）部署，本地大模型或重型依赖（如本地 Embedding 模型）可能会瞬间吃满容器默认内存，触发 OOM（Out of Memory）被系统强制杀掉（表现为毫无征兆地退出）。
- **端口被占**：默认的 `8123` 或 `2024` 端口如果残留了上一次未正常退出的僵尸进程，新服务会在健康检查失败后自动退出。

快速定位方法

在终端启动服务时，观察崩溃前最后几行的 **Traceback 报错信息**（重点看 `ERROR` 或 `Exception` 关键字），或者检查 `langgraph.json` 中指定的入口路径与变量名是否一致。

如果你方便提供以下信息，我可以帮你直接定位具体原因：

- 终端崩溃时的**完整错误日志（Traceback）**
- 你使用的**启动命令**（如 `langgraph dev` 还是 `langgraph up`）
- 入口 `.py` 文件的**核心结构代码**（隐藏 API Key 等敏感信息）

## 2.根据用户的代码进行进一步诊断

### 2.1用户的问题代码

使用langgraph dev

核心文件代码如下
from dotenv import load_dotenv
load_dotenv(override=True)
import os
from deepagents import create_deep_agent, SubAgent, AsyncSubAgent
from langchain.agents.middleware import TodoListMiddleware

错误日志

ValueError: Could not find graph 'graph' in './async_agent_test.py'. Please check that:
1. The file exports a variable named 'graph'
2. The variable name in your config matches the export name
   Did you mean to use one of the following?
        - ./async_agent_test.py:deep_agent

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "D:\Programs\Python311\Lib\site-packages\starlette\routing.py", line 675, in lifespan
    async with self.lifespan_context(app) as maybe_state:
  File "D:\Programs\Python311\Lib\contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "D:\Programs\Python311\Lib\site-packages\langgraph_api\timing\timer.py", line 240, in combined_lifespan
    await stack.enter_async_context(ls(app))
  File "D:\Programs\Python311\Lib\contextlib.py", line 650, in enter_async_context
    result = await _enter(cm)
             ^^^^^^^^^^^^^^^^
  File "D:\Programs\Python311\Lib\contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "D:\Programs\Python311\Lib\site-packages\langgraph_api\runtime\lifespan.py", line 39, in lifespan
    async with (
  File "D:\Programs\Python311\Lib\contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "D:\Programs\Python311\Lib\site-packages\langgraph_api\runtime\lifespan.py", line 237, in _lifespan
    await graph.collect_graphs_from_env(True)
  File "D:\Programs\Python311\Lib\site-packages\langgraph_api\graph.py", line 674, in collect_graphs_from_env
    raise GraphLoadError(spec, exc) from exc
langgraph_api.utils.errors.GraphLoadError: Failed to load graph 'async_agent_test' from ./async_agent_test.py: Could not find graph 'graph' in './async_agent_test.py'. Please check that:
1. The file exports a variable named 'graph'
2. The variable name in your config matches the export name
Did you mean to use one of the following?
        - ./async_agent_test.py:deep_agent
 [uvicorn.error] api_variant=local_dev langgraph_api_version=0.20.7 thread_name=MainThread
2026-12-25T17:30:44.083127Z [error    ] Application startup failed. Exiting. [uvicorn.error] api_variant=local_dev langgraph_api_version=0.20.7 thread_name=MainThread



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

### 2.2解决方案

崩溃的直接原因是 **`langgraph.json` 配置文件中默认寻找名为 `graph` 的变量，但你的代码中导出的是 `deep_agent`**，同时你还在文件顶层直接运行了耗时的 `deep_agent.invoke(...)` 阻塞了服务启动。

这也就解释了为什么它“运行了十几秒才崩溃”：

1. `langgraph dev` 导入你的 `async_agent_test.py` 时，先花十几秒执行了最底下的 `deep_agent.invoke(...)` 推理请求。
2. 推理完成后，框架试图去文件里找 `graph` 变量，结果发现只有 `deep_agent`，于是直接抛出 `ValueError` 并退出服务。

你可以按以下两步修复：

1. 修改 `langgraph.json` 配置文件（或修改变量名）

打开项目根目录下的 `langgraph.json`，在 `"graphs"` 字段中明确指定冒号后的变量名为 `deep_agent`：

json

```
{
  "dependencies": ["."],
  "graphs": {
    "async_agent_test": "./async_agent_test.py:deep_agent"
  },
  "env": ".env"
}
```

 

*(或者不改 `langgraph.json`，直接把 Python 文件里的变量名改为 `graph = create_deep_agent(...)` 也可以。)*

2. 把测试代码移入 `if __name__ == "__main__":` 中

部署为服务时，**绝对不要**在文件顶层直接运行 `invoke`，否则每次启动服务都会先跑一遍测试任务，严重拖慢启动速度甚至引发超时。

修改后的 `async_agent_test.py` 结构如下：

python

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

 

修改完成后，重新运行 `langgraph dev`，服务应该就能在几秒内正常启动了。另外注意你代码中的 `AsyncSubAgent` 参数 `graph_id=None`——如果后续在调用子智能体时报错，需要将其指向在 `langgraph.json` 中注册的另一个图 ID。

## 3.然后服务就正常启动了，

![image-20261225121400626](./用langgraph把一个py文件部署为服务后，值运行了十几秒钟就崩溃？.assets/image-20261225121400626.png)

### 还会自动打开langsmith

![image-20261225121625555](./用langgraph把一个py文件部署为服务后，值运行了十几秒钟就崩溃？.assets/image-20261225121625555.png)