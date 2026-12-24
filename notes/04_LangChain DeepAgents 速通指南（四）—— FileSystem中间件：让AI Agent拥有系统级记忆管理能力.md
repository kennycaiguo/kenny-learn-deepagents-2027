上篇文章[《LangChain DeepAgents 速通指南（三）—— 让Agent告别混乱：Tool Selector与Todo List中间件解析》](https://zhuanlan.zhihu.com/p/2011937826481121170) 深入探讨了`ToolSelector`和`TodoList`两个中间件，`ToolSelector`中间件能够在调用主模型前，利用大模型智能筛选相关工具。`TodoList`中间件通过注入`write_todo`工具函数，让Agent在遇到复杂任务时自动拆解子任务并维护状态。正是这两者的协同，显著提升了 LangChain DeepAgents 框架下智能体执行复杂任务的效能。

通过前几篇的学习大家已经具备了构建“能调用工具、执行任务的智能体”的基本能力。然而，当任务复杂度进一步提升，一个棘手的问题逐渐浮出水面——**上下文窗口的管理**。智能体依赖的工具（如网页搜索、RAG 检索）常常返回大量信息，这些冗长的内容会迅速填满有限的上下文窗口，导致模型性能下降，甚至遗忘关键指令。此时需要一种机制，让智能体能够将重要信息“存档”下来，待需要时再读取——这正是 **FileSystem 中间件**的用武之地。

本文将带大家深入理解 LangChain DeepAgents 中的 **FileSystem 中间件**，学习如何为智能体赋予文件管理能力，并通过四种不同的后端配置，实现从短期草稿到[长期记忆](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=长期记忆&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLplb_mnJ_orrDlv4YiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.mfxhe8kIOzNp2nTuq6dAniNnqFsh_dZk1xwPZGgTtUo&zhida_source=entity)的灵活存储。

## 一、为什么需要 FileSystem 中间件？

在构建具备长期运行能力的智能体时，**记忆**是维持智能体状态一致性的核心要素。以近期备受关注的小龙虾 OpenClaw 项目为例（关于其原理，可参考笔者的文章[《一文读懂 OpenClaw 核心特性与原理解析》](https://zhuanlan.zhihu.com/p/2002364598624466607)），该项目正是通过将用户与大模型的对话历史、用户偏好等内容写入后端的文件系统，实现了对用户记忆的持久化保持。而作为“宇宙最强智能体框架”的 LangChain，自然也提供了类似的能力。

LangChain DeepAgents 框架中的 **FileSystem 中间件**，正是为解决智能体的记忆问题而设计的。它允许智能体将关键信息以**文件形式**写入本地或内存中的“[文件系统](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=2&q=文件系统&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLmlofku7bns7vnu58iLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MiwiemRfdG9rZW4iOm51bGx9.pnisVm5_Gss7aL5NgAcJUGeD8CoFND-LE93pkNMytgI&zhida_source=entity)”，并在后续步骤中随时读取、修改或追加内容。这相当于为 Agent 配备了一个私人笔记本，使其能够跨越多次交互保持记忆一致性，从而支撑起更加复杂、长期的自动化任务流程。

## 二、快速上手FileSystem中间件

## 1. 安装依赖

在使用 FileSystem 中间件之前，需要先安装 LangChain DeepAgents 的相关依赖。执行以下命令即可安装 `deepagents` 包：

```python3
pip install deepagents
```

## 2. 基本使用示例

接下来笔者通过示例代码带大家了解 `FileSystemMiddleware` 中间件的基本用法。与其他中间件一样，它需要传入 `create_agent` API 的 `middlewares` 配置中。配置完成后，Agent 将自动获得以下四个文件操作工具：

- **`ls`**：列出当前文件系统中的文件列表。
- **`read_file`**：读取指定文件的全部内容或特定行数。
- **`write_file`**：创建新文件并写入内容。
- **`edit_file`**：对已有文件进行修改（支持追加、替换等操作）。

```text
from langchain.agents import create_agent
from langchain_deepagents import FileSystemMiddleware

agent = create_agent(
    model=model,
    middlewares=[
        FileSystemMiddleware(
            # 核心配置参数：BACKEND，决定记忆的存储方式
            backend=None,
            # 可选：自定义系统提示和工具描述
            system_prompt="Write to the filesystem when...",
            custom_tool_descriptions={
                "ls": "Use the 1s tool when..."
                "read file":"Use the read file tool to.
        )
    ]
)
```

### 3. 参数说明

`FileSystemMiddleware` 的主要参数如下：

- **`backend`**（可选）：该参数决定记忆的存储模式，是 FileSystem 中间件的核心配置，后续章节将重点展开讲解。
- **`system_prompt`**（可选）：允许开发者重写默认的系统提示词，以引导 Agent 在何时使用文件操作。
- **`custom_tool_descriptions`**（可选）：可用于自定义各个工具的描述文本，以适应特定场景的需求。

在初步使用时，通常无需额外配置 `system_prompt` 和 `custom_tool_descriptions`，直接使用默认设置即可快速体验文件系统管理能力。

## 三、Backend 参数详解：四种存储模式

`FileSystemMiddleware` 的核心在于 `backend` 参数，它决定了文件的存储位置和生命周期，直接影响智能体记忆的持久化程度。LangChain DeepAgents 针对不同应用场景，提供了四种内置后端类型，下面笔者将逐一介绍。

### 3.1 FileSystemBackend：访问本地磁盘

`FileSystemBackend` 赋予 Agent 直接访问本地文件系统的能力，允许它在指定目录下读写真实文件。配置时需要设置 `backend` 为 `FileSystemBackend` 实例，并通过 `root_dir` 参数限定可操作的根目录，确保访问范围受控。此外，`virtual_mode` 参数可以隐藏[绝对路径](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=绝对路径&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLnu53lr7not6_lvoQiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.rdrjOxOXNc2aSqJAg95_im-ylIv622lr0aQfBlfgdok&zhida_source=entity)，进一步提升安全性。

笔者编写了如下示例代码测试 `FileSystemBackend` 的使用：

```text
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from deepagents import FilesystemMiddleware
from deepagents.backends import FilesystemBackend
from langchain.messages import HumanMessage

load_dotenv()

model = ChatDeepSeek(
    model="deepseek-chat",
)

agent_local = create_agent(
    model=model,
    tools=[],
    middleware=[
        FilesystemMiddleware(
            backend=FilesystemBackend(root_dir="./test_dir", virtual_mode=True)
        )
    ]
)

res = agent_local.invoke(
    {
        'messages': [HumanMessage("调用工具写入一个文件，文件名为:测试.txt, 内容为: '测试'")]
    }
)

print(res)
```

运行结果如下图所示，可以看到在 `test_dir` 目录下生成了 `测试.txt` 文件，内容为 `测试`：

![img](https://pica.zhimg.com/v2-9432ccdb7d599f95e7bdf6a78c296430_1440w.jpg)

![img](https://picx.zhimg.com/v2-09cc8a727d495d5ca9b9352774294721_1440w.jpg)

**注意：** 使用 `FileSystemBackend` 时需格外注意文件安全性。由于大模型存在幻觉和不稳定性，建议对敏感文件提前进行备份和保护。

### 3.2 [StateBackend](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=StateBackend&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiJTdGF0ZUJhY2tlbmQiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9._pmbJM24iljVdlqjI3Je4Qa9xGPwCbdquCcqaR0gG3Q&zhida_source=entity)：线程级短期记忆

`StateBackend` 将文件系统“嵌入”到 Agent 的运行状态（State）中，文件内容仅存在于当前线程的生命周期内。它就像一个**草稿纸**，适合在单次任务中临时记录中间信息，任务结束后内容自动释放，不留痕迹。

配置时需要使用 Lambda [表达式](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=表达式&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLooajovr7lvI8iLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.ib5sw_zrqOQxZQacPkhMU6oUV1jes20O4b4bpjILijE&zhida_source=entity)延迟创建后端对象，因为状态是在运行时动态绑定的。示例如下：

```text
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from deepagents import FilesystemMiddleware
from deepagents.backends import FilesystemBackend, StateBackend
from langchain.messages import HumanMessage

load_dotenv()

model = ChatDeepSeek(
    model="deepseek-chat",
)
agent_local = create_agent(
    model=model,
    tools=[],
    middleware=[
        FilesystemMiddleware(
            backend=lambda runtime: StateBackend(runtime)
        )
    ]
)

res = agent_local.invoke(
    {
        'messages': [
            HumanMessage("调用工具写入一个文件，文件名为:测试.txt, 内容为: '你好帅'"),
            HumanMessage('调用工具读取名为测试.txt的文件，告诉我里面的内容')
        ]
    },
)

print(res['messages'][-1].content)
```

运行结果如下，单个线程中 Agent 成功读取了之前写入的内容：

![img](https://picx.zhimg.com/v2-f256753f4491a324041bfd43438b2b59_1440w.jpg)

### 3.3 [StoreBackend](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=StoreBackend&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiJTdG9yZUJhY2tlbmQiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.DevXOKeX919ydsjMaoc8NlrlntvpNEBLicqvKPh_h_0&zhida_source=entity)：跨线程长期记忆

若希望文件内容能在多次对话、多个线程中共享，`StoreBackend` 是最佳选择。它基于一个独立的**存储对象**来持久化文件，该存储对象的生命周期决定了文件的生命周期，非常适合需要长期保存记忆或跨会话执行指令的场景。

使用步骤如下：

1. 实例化一个存储对象，例如 `InMemoryStore`（也可自定义持久化存储，如[数据库存储](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=数据库存储&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLmlbDmja7lupPlrZjlgqgiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9._RlzHEiM24EHhVp0lTWSPpj1b1ffH-e6InCMB5lCM28&zhida_source=entity)）。
2. 将存储对象通过 `store` 参数传入后端。

关于 `InMemoryStore` 的使用涉及到 LangGraph 的长短期记忆原理，大家可参考笔者文章：[深入浅出 LangGraph AI Agent 智能体开发教程（九）—— LangGraph 长短期记忆管理](https://zhuanlan.zhihu.com/p/1957027968468645281)。

示例代码如下：

```text
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from deepagents import FilesystemMiddleware
from deepagents.backends import FilesystemBackend, StateBackend, StoreBackend
from langchain.messages import HumanMessage
from langgraph.store.memory import InMemoryStore

load_dotenv()

model = ChatDeepSeek(
    model="deepseek-chat",
)
store = InMemoryStore()
agent_local1 = create_agent(
    model=model,
    tools=[],
    store=store,
    middleware=[
        FilesystemMiddleware(
            backend=lambda runtime: StoreBackend(runtime)
        )
    ]
)

agent_local1.invoke({
    'messages':[
        HumanMessage("调用工具写入一个文件，文件名为:测试.txt, 内容为: '你好帅'"),
    ]
})

agent_local2 = create_agent(
    model=model,
    tools=[],
    store=store, # 同一个store实例
    middleware=[
        FilesystemMiddleware(
            backend=lambda runtime: StoreBackend(runtime)
        )
    ]
)

res = agent_local2.invoke(
    {
        'messages': [
            HumanMessage('调用工具读取名为测试.txt的文件，告诉我里面的内容')
        ]
    },
)

print(res['messages'][-1].content)
```

执行结果如下图所示，第二个 Agent 能够读取第一个 Agent 写入的内容，说明存储对象独立于线程，写入的内容不会随线程结束而消失：

![img](https://pica.zhimg.com/v2-488e6bed210ad355c9118d5c91dabd18_1440w.jpg)

### 3.4 [CompositeBackend](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=CompositeBackend&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiJDb21wb3NpdGVCYWNrZW5kIiwiemhpZGFfc291cmNlIjoiZW50aXR5IiwiY29udGVudF9pZCI6MjcxMzEzNzg1LCJjb250ZW50X3R5cGUiOiJBcnRpY2xlIiwibWF0Y2hfb3JkZXIiOjEsInpkX3Rva2VuIjpudWxsfQ.cX2kH_3NJApjTc5Ozx4D7Z6mEl0I43SwN1el45XmKi0&zhida_source=entity)：复合后端（混合存储）

在实际应用中，往往同时需要短期草稿和长期存储。`CompositeBackend` 允许将 `StateBackend` 和 `StoreBackend` 组合使用，实现“临时文件进状态，重要文件进仓库”的混合模式。智能体可根据文件路径，将不同数据[路由](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=路由&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLot6_nlLEiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.ONIOWTBsmo_3xkArQBzi_yC2DUtVemg9K0RBoojd5Ug&zhida_source=entity)到对应的后端。

**工作原理**：
创建 `CompositeBackend` 时，通过 `routes` 参数配置一个路径前缀到后端实例的[映射字典](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=映射字典&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLmmKDlsITlrZflhbgiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.wSmxEQ0urLotoJV77gRnowkI9ai7rmMokqsrOWV2IQo&zhida_source=entity)，并指定一个默认后端：

- **`default`（默认后端）** ：所有不匹配任何特殊前缀的文件操作，都会被路由到此后端处理。通常设置为 `StateBackend`，用于存放会话内的临时文件。
- **`routes`（[路由规则](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=路由规则&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLot6_nlLHop4TliJkiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.n7iqC9hx9n2ptEXTKowBsH42f0qasjTMu_z2rJ83amA&zhida_source=entity)）** ：字典形式，键为路径前缀（如 `"/memories/"`），值为对应的后端实例（如 `StoreBackend`）。当 Agent 操作文件（如 `read_file`、`write_file`）时，`CompositeBackend` 会检查文件路径是否以某个[路由前缀](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=路由前缀&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLot6_nlLHliY3nvIAiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.ApnygWcX6RoQ1hxdyIyDU4fcOcqFp2Iv7I4B1d2v95c&zhida_source=entity)开头，若是，则将该操作转发给对应的后端。

**路径前缀剥离**：值得注意的是，`CompositeBackend` 在将文件传递给具体后端存储之前，会**自动剥离匹配到的路由前缀**。例如，Agent 写入 `/memories/preferences.txt` 时，实际存储在 `StoreBackend` 中的文件路径为 `/preferences.txt`。这一设计实现了逻辑路径（智能体看到的）与物理存储路径的解耦，使路由规则更加灵活。

下面通过示例演示 `CompositeBackend` 的使用：

```text
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_deepseek import ChatDeepSeek
from deepagents import FilesystemMiddleware
from deepagents.backends import FilesystemBackend, StateBackend, StoreBackend, CompositeBackend
from langchain.messages import HumanMessage
from langgraph.store.memory import InMemoryStore

load_dotenv()

model = ChatDeepSeek(
    model="deepseek-chat",
)

store = InMemoryStore()

composite_backend = lambda runtime: CompositeBackend(
    default=StateBackend(runtime),
    routes={
        "/memories/": StoreBackend(runtime)
    }
)

agent = create_agent(
    model=model,
    store=store,
    middleware=[
        FilesystemMiddleware(
            backend=composite_backend
        )
    ]
)

config1 = {"configurable": {"thread_id": '1'}}

# 智能体将 "preferences.txt" 写入 /memories/ 路径
agent.invoke({
    "messages": [{"role": "user", "content": "我最爱的水果是草莓, 请把我的偏好保存在/memories/preferences.txt"}]
}, config=config1)

config2 = {"configurable": {"thread_id": '2'}}

res = agent.invoke({
    "messages": [{"role": "user", "content": "请从/memories/获取我最爱的水果是什么?"}]
}, config=config2)

print(res['messages'][-1].content)
```

执行结果如下图所示，第二个线程的 Agent 成功读取了第一个线程中写入的 `/memories/` 下的文件，说明复合后端成功将持久化数据路由到了[共享存储](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=共享存储&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLlhbHkuqvlrZjlgqgiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.QV3ACJTutHFU8PhykNOyp2EgyF_WgnBBFK3-pW1w2mA&zhida_source=entity)。这也揭示了中间件命名为 `FileSystemMiddleware` 的缘由：无论后端是内存还是真实文件，都可以被抽象成一个统一的虚拟文件系统供 Agent 使用。

![img](https://pic4.zhimg.com/v2-5d325c58745e14cdd71b8ec64e11250d_1440w.jpg)

灵活的应用场景利用 `routes` 参数，大家可以轻松实现各种复杂的记忆策略，甚至可以构建出类似小龙虾 OpenClaw 项目的个性化记忆系统：

1. **用户偏好记忆**：将用户在不同对话中表达的偏好（如“用简洁的语言回答”）持久化保存在 `/memories/preferences.txt` 中，让智能体在未来的所有互动中自动遵循。
2. **自改进指令**：智能体可根据用户反馈，动态更新存储在 `/memories/instructions.txt` 中的系统指令，实现[自我迭代](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=自我迭代&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLoh6rmiJHov63ku6MiLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.7xOZ9COKJuG-VI7wfTQM2n29FAp6Z_1HvA-86ZOF97s&zhida_source=entity)优化。
3. **跨会话知识库**：在进行研究项目时，将收集的资料、阶段性笔记保存在 `/memories/research/` 目录下，确保进度跨越多天、多次对话也不会丢失。
4. **混合存储策略**：可将 `/memories/` 路由到生产级的 `PostgresStore` 实现可靠持久化，同时默认后端仍使用快速、临时的 `StateBackend` 处理会话内临时文件，满足不同数据对持久性的要求。

## 四、理解不同后端的存储原理

选择合适的后端类型，关键在于评估 Agent 的实际需求：是否需要跨对话保持记忆？记忆的敏感程度如何？不同后端对应不同的存储机制和生命周期，理解其原理有助于做出正确决策。

- **StateBackend**：基于运行时（Runtime）的 `state` 对象实现文件存储。`state` 对象与当前线程绑定，线程销毁时，其中存储的文件内容也随之释放。这种后端适用于**单次会话内的临时记忆**，例如记录中间计算结果或上下文缓存，任务结束后无需保留。
- **StoreBackend**：利用运行时聚合的 `store` 对象进行文件存储。`store` 对象独立于线程，其生命周期由开发者控制，因此可以实现跨线程、跨会话的**长期记忆共享**。适合需要持久化用户偏好、全局配置或跨多次对话积累知识库的场景。
- **FileSystemBackend**：直接操作操作系统文件，文件持久化在磁盘上，具有最高的持久性。但使用时需特别注意并发写入冲突和文件权限管理，适用于需要与外部系统交换文件、或存储大规模非结构化数据的场景。
- **CompositeBackend**：组合多个后端，通过路由规则将不同路径的文件操作分发到对应的后端实例。文件写入时，根据路径前缀决定目标存储；读取时，则可能需要定义优先级或合并策略。这种后端适合构建**分层记忆系统**，例如将临时文件保存在内存状态中，而将重要记忆持久化到共享存储或磁盘。

理解这些后端的底层存储原理，可以帮助大家在设计智能体时，根据记忆的持久性要求和[数据敏感性](https://zhida.zhihu.com/search?content_id=271313785&content_type=Article&match_order=1&q=数据敏感性&zd_token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJ6aGlkYV9zZXJ2ZXIiLCJleHAiOjE3OTgyNDgyMjQsInEiOiLmlbDmja7mlY_mhJ_mgKciLCJ6aGlkYV9zb3VyY2UiOiJlbnRpdHkiLCJjb250ZW50X2lkIjoyNzEzMTM3ODUsImNvbnRlbnRfdHlwZSI6IkFydGljbGUiLCJtYXRjaF9vcmRlciI6MSwiemRfdG9rZW4iOm51bGx9.3jfWU29HmMVl6f1W_hcqRRYOo52nc5hkl4eC0fl1azY&zhida_source=entity)，灵活选择最合适的存储方案。

以上就是本期分享的全部内容，本文的全部代码可关注笔者的同名微信公众号**大模型真好玩**，每期分享涉及的代码均可在公众号私信: **LangChain智能体开发**免费获取。

## 五、总结

FileSystem 中间件为 Agent 赋予文件管理能力，通过四种后端实现不同层级的记忆：StateBackend（线程级短期记忆）、StoreBackend（跨线程长期记忆）、FileSystemBackend（本地磁盘持久化）和 CompositeBackend（混合路由），从而灵活应对从临时草稿到长期记忆的存储需求，有效管理上下文窗口。本期内容结束后，关于LangChain DeepAgents框架的典型中间件介绍也就基本结束啦，从下期分享开始，笔者将和大家一起正式开始`deepagents`框架的学习，大家敬请期待~

本系列相关内容均列于笔者的专栏[《深入浅出LangChain&LangGraph AI Agent 智能体开发》](https://www.zhihu.com/column/c_1928432715688019821)，该专栏适合所有对 LangChain 感兴趣的学习者，无论之前是否接触过 LangChain。该专栏基于笔者在实际项目中的深度使用经验，系统讲解了使用LangChain/LangGraph如何开发智能体，目前已更新 41 讲，并持续补充实战与拓展内容。欢迎感兴趣的同学关注笔者的知乎账号与专栏，也可关注笔者的同名微信公众号**大模型真好玩**，每期分享涉及的代码均可在公众号私信: **LangChain智能体开发**免费获取。