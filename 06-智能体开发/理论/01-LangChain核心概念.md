# LangChain 核心概念

<a id="toc"></a>
## 目录
- [智能体是什么](#agent)
- [核心组件](#components)
- [消息与模型](#messages)
- [工具定义](#tools)
- [create_agent 快速建智能体](#create)
- [中间件](#middleware)
- [v1 命名空间与迁移](#v1)
- [选型建议](#choice)
- [资源](#resources)

![智能体分层架构](../assets/agent-architecture.svg)

<a id="agent"></a>
## 智能体是什么
普通 LLM 调用是"输入文本 → 输出文本"；**智能体（Agent）** 是"模型 + 工具 + 循环 + 状态"：模型根据当前上下文决定要不要调用工具，工具执行后把结果写回上下文，再交给模型继续判断，直到给出最终答案或触发停机条件。

```text
用户目标 → [模型推理] ── 需要外部信息/动作 ──→ [工具执行] ── 工具结果 ──┐
                ▲                                                    │
                └──────────────────── 追加到消息列表 ───────────────────┘
                └── 不需要工具 ──→ 最终回答 / 结构化输出
```

LangChain 提供**模型、工具、消息、中间件与预构建智能体**；LangGraph 提供**显式状态机、持久化、人在环路与多智能体编排**。两者是同一套技术栈的上下层，不是竞争关系。

<a id="components"></a>
## 核心组件
| 组件 | 作用 | 常用入口 |
| --- | --- | --- |
| ChatModel | 统一对话模型接口，支持工具调用与流式 | `init_chat_model`、`BaseChatModel` |
| Message | 对话与工具结果的数据结构 | `HumanMessage`、`AIMessage`、`ToolMessage`、`SystemMessage` |
| Tool | 把 Python 函数/API 暴露给模型调用 | `@tool`、`BaseTool` |
| Agent | 模型与工具的 ReAct 循环 | `create_agent`、`AgentState` |
| Middleware | 在模型/工具调用前后插入逻辑 | `AgentMiddleware`、`before_model`、`wrap_tool_call` |
| Checkpointer | 保存每一步状态，支持恢复与回放 | `InMemorySaver`、`SqliteSaver` |
| Runnable | 统一调用协议（`invoke`/`ainvoke`/`stream`/`batch`） | LCEL 组合 |

<a id="messages"></a>
## 消息与模型
消息列表就是智能体的"工作记忆"。v1 中推荐：

```python
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, AIMessage, ToolMessage

model = init_chat_model("openai:gpt-4o-mini")   # 也可 "anthropic:..." / "deepseek:..."
resp = model.invoke([HumanMessage(content="用一句话解释动作块")])
print(resp.content)
```

| 消息类型 | 谁产生 | 关键字段 |
| --- | --- | --- |
| `SystemMessage` | 开发者 | 角色、约束、输出格式 |
| `HumanMessage` | 用户 | `content` |
| `AIMessage` | 模型 | `content`、`tool_calls`（模型请求调用的工具） |
| `ToolMessage` | 工具节点 | `content`、`tool_call_id`（与请求一一对应） |

`tool_calls` 与 `tool_call_id` 是工具调用闭环的关键：每个 `AIMessage.tool_calls` 都必须有对应的 `ToolMessage` 回填，否则多数模型 API 会报错。

<a id="tools"></a>
## 工具定义
用 `@tool` 把普通函数变成模型可调用的工具；**函数签名 + 类型标注 + docstring 共同构成工具 schema**，模型靠它们决定何时调用、传什么参数。

```python
from langchain.tools import tool

@tool
def get_joint_limits(joint_name: str) -> str:
    """查询指定机械臂关节的安全角度范围（单位：度）。"""
    limits = {"joint_1": (-120, 120), "joint_2": (-90, 90)}
    return f"{joint_name}: {limits.get(joint_name, '未知关节')}"
```

工具设计要点：
1. **名字与文档写清楚**：模型只读得到 name/description/参数说明，不会读你的实现。
2. **参数尽量小而明确**：优先 `str`/`int`/`float`/`Literal`，少用嵌套自由字典。
3. **返回值可解析**：返回紧凑文本或 JSON，不要把整张图像/大日志塞进上下文。
4. **工具是副作用边界**：只读工具可自动执行；写操作、运动控制、发送消息要有校验与确认。
5. **错误也返回文本**：抛异常会中断循环，返回 `"参数错误：..."`，让模型自行修正往往更稳。

<a id="create"></a>
## create_agent 快速建智能体
LangChain v1 推荐用 `create_agent` 建标准工具循环；它底层编译为 LangGraph 图，自带工具校验、状态与中间件扩展点。

```python
from langchain.agents import AgentState, create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool

@tool
def add(a: int, b: int) -> int:
    """返回两个整数之和。"""
    return a + b

class TaskState(AgentState):
    task_id: str                      # 自定义状态字段，TypedDict 风格

agent = create_agent(
    model=init_chat_model("openai:gpt-4o-mini"),
    tools=[add],
    system_prompt="你是机器人任务助手，回答简洁。",
    state_schema=TaskState,
)

result = agent.invoke({
    "messages": [{"role": "user", "content": "计算 3 + 5"}],
    "task_id": "t-001",
})
print(result["messages"][-1].content)
```

常用调用方式：
- `agent.invoke(input, config={"configurable": {"thread_id": "s1"}})`：一次运行，返回完整状态。
- `agent.stream(input, stream_mode="values")` / `stream_mode="updates"`：逐节点观察中间过程。
- `agent.ainvoke(...)` / `agent.astream(...)`：异步版本，适合并发服务。

> `create_agent` 的 `state_schema` 只支持 `TypedDict`（v1 不再支持 Pydantic 状态类）；结构化输出使用 `ToolStrategy` 或 `ProviderStrategy`。

<a id="middleware"></a>
## 中间件
中间件让你不改图结构就插入横切逻辑，典型用途：动态换模型、限流、工具参数校验、PII 脱敏、人工审批、日志追踪。

| 钩子 | 时机 | 典型用途 |
| --- | --- | --- |
| `before_model` | 调用模型前 | 裁剪历史、注入上下文、预算检查 |
| `wrap_model_call` | 包住模型调用 | 按复杂度动态选模型、重试、缓存 |
| `after_model` | 模型返回后 | 审查输出、记录 token |
| `wrap_tool_call` | 包住工具调用 | 参数校验、超时、异常转文本、权限确认 |

```python
from langchain.agents.middleware import AgentMiddleware

class LogToolsMiddleware(AgentMiddleware):
    def wrap_tool_call(self, request, handler):
        print("调用工具：", request.tool_call["name"])
        return handler(request)
```

<a id="v1"></a>
## v1 命名空间与迁移
LangChain v1 精简了包结构；旧教程里大量 `langchain.chains`、`langchain.retrievers` 已移入 `langchain-classic`。

| 旧写法（v0） | 新写法（v1） |
| --- | --- |
| `from langgraph.prebuilt import create_react_agent` | `from langchain.agents import create_agent` |
| `create_react_agent(model, tools, prompt=...)` | `create_agent(model, tools, system_prompt=...)` |
| `from langchain_core.messages import ...` | `from langchain.messages import ...`（兼容重导出） |
| `from langchain.chains import LLMChain` | 安装 `langchain-classic` 后 `from langchain_classic.chains import ...` |
| `config["configurable"]` 传运行时上下文 | 通过中间件 / `context` 注入 |

<a id="choice"></a>
## 选型建议
| 需求 | 推荐 |
| --- | --- |
| 单智能体 + 若干工具 + 标准 ReAct | `create_agent` |
| 固定步骤流水线、显式分支/循环、并行 | `StateGraph` |
| 人工审批、断点续跑、时间旅行 | `StateGraph` + `checkpointer` + `interrupt` |
| 多个专职智能体分工 | `StateGraph` 子图 / 主管节点 |
| 需要可观测性与在线评测 | LangSmith 追踪 + 数据集评测 |

<a id="resources"></a>
## 资源
- [LangChain Python 文档](https://docs.langchain.com/oss/python/langchain/overview)
- [LangChain v1 迁移指南](https://docs.langchain.com/oss/python/migrate/langchain-v1)
- [LangGraph 中文教程](https://langgraph.org.cn/)
- [本模块演示：langchain_agent](../demos/langchain_agent/README.md)
