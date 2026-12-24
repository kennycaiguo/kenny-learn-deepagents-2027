搭建 **LangChain 1.x + LangGraph + Deep Agents** 开发环境（支持 Python 和 Node.js/TypeScript），核心在于安装独立的 [deepagents](https://pypi.org/project/deepagents/) 包，它会自动拉取兼容的最新版 LangChain（1.x）与 LangGraph 运行时。

以下为你提供 **Python（推荐）** 与 **JavaScript/TypeScript** 两套环境的完整搭建步骤。

方案一：Python 环境搭建（推荐 `uv`）

[Deep Agents](https://docs.langchain.com/oss/python/deepagents/quickstart) 要求 **Python 3.11+**（支持 3.11 ～ 3.14）。

1. 初始化项目与虚拟环境

bash

```
# 创建项目目录并初始化
mkdir my-deep-agent && cd my-deep-agent
uv init --python 3.12
```

 

*(若未使用 `uv`，可用 `python -m venv .venv` 创建虚拟环境并激活)*

2. 安装核心依赖

安装 `deepagents` 时会自动安装 `langchain`（1.x）、`langchain-core`、`langgraph`、`langsmith` 以及主流模型集成包。建议同时安装 `python-dotenv` 管理密钥： [[1](https://zread.ai/langchain-ai/deepagents/2-quick-start), [2](https://segmentfault.com/a/1190000047541813)]

bash

```
# 使用 uv 安装（自动锁定版本并安装核心依赖）
uv add "deepagents>=0.7.50" langchain-openai python-dotenv

# 或者使用 pip 安装
pip install "deepagents>=0.7.50" langchain-openai python-dotenv
```

 

- 

- **按需安装扩展包.** 若需本地 QuickJS 代码沙箱或视频处理，可安装 `uv add "deepagents[quickjs,video]"`；若需联网搜索工具可补充 `uv add tavily-python`。 [[1](https://github.com/datawhalechina/deepagents-in-action/blob/main/content/ch02-quickstart.md), [2](https://zread.ai/langchain-ai/deepagents/2-quick-start)]
- 

- 配置环境变量（`.env`）

在项目根目录创建 `.env` 文件，配置大模型 API Key（兼容 OpenAI 接口的国内/中转服务或官方 Key 均可）及可选的 [LangSmith](https://smith.langchain.com/) 追踪： [[1](https://docs.langchain.com/oss/python/deepagents/quickstart), [2](https://github.com/datawhalechina/deepagents-in-action/blob/main/content/ch02-quickstart.md)]

env

```
OPENAI_API_KEY="your-api-key"
OPENAI_BASE_URL="https://openai.com" # 如使用中转或国内兼容接口可替换

# 可选：开启 LangSmith 监控调试（强烈推荐用于观察子 Agent 调用）
LANGSMITH_TRACING=true
LANGSMITH_API_KEY="your-langsmith-key"
LANGSMITH_PROJECT="deep-agent-dev"
```

 

4. 最小化验证脚本（`main.py`）

运行以下代码，验证三层框架（LangChain 模型初始化 + LangGraph 状态检查点 + Deep Agents 规划与虚拟文件系统）是否正常协同：

python

```
import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import MemorySaver
from deepagents import create_deep_agent

load_dotenv()

llm = init_chat_model("openai:gpt-4o-mini")
agent = create_deep_agent(model=llm, checkpointer=MemorySaver())
res = agent.invoke({"messages": [("user", "制定学习计划并写入 plan.md")]}, {"configurable": {"thread_id": "t1"}})
print(res["messages"][-1].content)
```

 

运行 `uv run main.py`，若能看到 Agent 拆解任务并将内容写入虚拟文件系统，说明环境搭建成功。 [[1](https://docs.langchain.com/oss/python/deepagents/overview), [2](https://zread.ai/langchain-ai/deepagents/2-quick-start)]

方案二：Node.js / TypeScript 环境搭建

如果你需要在前端或 Node.js 服务中开发，可直接安装 [deepagentsjs](https://github.com/langchain-ai/deepagentsjs)。 [[1](https://github.com/langchain-ai/deepagentsjs)]

1. 安装依赖

`npm 7+` 或 `pnpm 8+` 会自动解析并安装同级依赖（`peerDependencies`），包括 `@langchain/core`、`@langchain/langgraph` 与 `langchain`： [[1](https://github.com/langchain-ai/deepagentsjs)]

bash

```
npm init -y
npm install deepagents @langchain/openai dotenv
```

 

*(若使用 Yarn，需手动补充安装 `@langchain/core @langchain/langgraph @langchain/langgraph-checkpoint langchain langsmith`)* [[1](https://github.com/langchain-ai/deepagentsjs)]

2. 快速验证（`index.mjs`）

javascript

```
import "dotenv/config";
import { ChatOpenAI } from "@langchain/openai";
import { createDeepAgent } from "deepagents";

const model = new ChatOpenAI({ model: "gpt-4o-mini" });
const agent = createDeepAgent({ model });
const out = await agent.invoke({ messages: [{ role: "user", content: "写一份简短调研提纲到 notes.md" }] });
console.log(out.messages.at(-1).content);
```

 

三者架构分工与使用建议

- 

- **LangGraph（底层运行时）.** 负责图编排、持久化检查点（`checkpointer`）、人工中断审批（`interrupt_on`）与流式状态管理。
- **LangChain 1.x（核心组件层）.** 提供统一的 `init_chat_model` 接口、工具封装与中间件机制。
- **Deep Agents（顶层驾驭框架 / Harness）.** 基于上述两层开箱即用地提供**任务规划清单**、**虚拟/本地文件系统**、**子 Agent 委派**与**长上下文自动摘要**，返回结果本身就是一个编译好的 LangGraph 图，可无缝接入 LangGraph Studio 调试。