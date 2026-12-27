# LangGraph 状态与图

<a id="toc"></a>
## 目录
- [三要素](#three)
- [State 与 reducer](#state)
- [节点](#nodes)
- [边与条件路由](#edges)
- [编译与运行](#compile)
- [循环与终止](#loop)
- [检查点与人在环路](#checkpoint)
- [并行与子图](#parallel)
- [调试与可视化](#debug)
- [资源](#resources)

<a id="three"></a>
## 三要素
LangGraph 把工作流建模为一张有向图，由三部分组成：

| 要素 | 是什么 | 职责 |
| --- | --- | --- |
| State | 共享状态（通常是 `TypedDict`） | 保存对话、中间结果、标志位；每个节点读它并返回"局部更新" |
| Node | 普通 Python 函数或 Runnable | 做实际工作：调模型、跑工具、查数据库、做判断 |
| Edge | 普通函数或固定跳转 | 决定下一个执行哪个节点；支持条件分支与循环 |

执行模型受 Pregel 启发：按"超级步骤（superstep）"推进，每一步执行当前激活的节点，把它们的返回按各通道的 reducer 合并进 State，再由边决定下一批节点。

<a id="state"></a>
## State 与 reducer
State 的每个键是一个**通道（channel）**。默认策略是"后写覆盖"；需要追加时给键标注 reducer。

```python
from typing import Annotated
from typing_extensions import TypedDict
from langchain.messages import AnyMessage
from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]  # 按消息 ID 追加/更新
    plan: list[str]                                       # 覆盖
    step: int
    done: bool
```

| reducer | 行为 | 适用 |
| --- | --- | --- |
| 默认（无标注） | 最后一次写入生效 | 状态标志、当前计划、计数器 |
| `add_messages` | 追加新消息，按 ID 更新旧消息 | 对话历史、工具调用记录 |
| `operator.add` | 列表拼接 | 纯日志追加（无法覆盖旧消息） |
| 自定义函数 | `def reduce(left, right): ...` | 去重、求和、冲突合并 |

`MessagesState` 是只含 `messages` 键的预定义状态，可直接继承扩展：

```python
from langgraph.graph import MessagesState

class AgentState(MessagesState):
    documents: list[str]
    approved: bool
```

> 消息通道**优先用 `add_messages` 而不是 `operator.add`**：人工中断后修改/重发消息需要按 ID 覆盖，单纯 append 会造成重复消息。

<a id="nodes"></a>
## 节点
节点签名是 `def node(state: State) -> dict`，返回的是**增量更新**，不是完整状态：

```python
def planner(state: State) -> dict:
    return {"plan": ["观察场景", "选择目标", "执行抓取"], "step": 0}
```

- 节点可以返回 `None` 表示不更新（常配合副作用使用）。
- 节点里可以调用 LangChain 的 `model.invoke(state["messages"])`，也可以用普通代码。
- 工具节点可直接复用 `ToolNode(tools)`：它读取最后一条 `AIMessage.tool_calls`，并行执行工具并回写 `ToolMessage`。
- 通过 `runtime` / `config` 传入运行时依赖（如 `thread_id`、数据库连接），不要写死在节点里。

<a id="edges"></a>
## 边与条件路由
```python
from typing import Literal
from langgraph.graph import START, END, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

def route(state: State) -> Literal["tools", END]:
    return "tools" if state["messages"][-1].tool_calls else END

builder = StateGraph(State)
builder.add_node("model", call_model)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "model")
builder.add_conditional_edges("model", route)      # 也可直接传 tools_condition
builder.add_edge("tools", "model")
```

| 边类型 | API | 用途 |
| --- | --- | --- |
| 固定边 | `add_edge(a, b)` | 顺序步骤 |
| 入口/出口 | `add_edge(START, a)`、`add_edge(a, END)` | 起止点 |
| 条件边 | `add_conditional_edges(src, func, mapping)` | 分支、循环、提前结束 |
| 动态任务分发 | `Send(node, arg)` | 并行处理列表中的多项 |

<a id="compile"></a>
## 编译与运行
```python
graph = builder.compile(checkpointer=checkpointer)

config = {"configurable": {"thread_id": "task-42"}}
out = graph.invoke({"messages": [{"role": "user", "content": "拿起红色药片"}]}, config)

for chunk in graph.stream(..., config, stream_mode="updates"):
    print(chunk)   # 每完成一个节点就输出一次增量
```

| 方法 | 返回 | 场景 |
| --- | --- | --- |
| `invoke` | 最终完整状态 | 批处理、测试 |
| `stream` | 按节点/值流式增量 | 前端展示、长任务进度 |
| `ainvoke` / `astream` | 异步版本 | 并发请求 |
| `get_state(config)` | 某时刻快照 | 检查中断点、时间旅行 |

编译时会检查 `START` 可达性与边端点是否存在；**必须先 `compile()` 才能运行**。

<a id="loop"></a>
## 循环与终止
智能体循环通常长这样：`START → model → (有 tool_calls ? tools → model : END)`。

防止死循环的三种手段：
1. **明确终止条件**：条件边检查 `done`、`remaining_steps` 或最终回答。
2. **递归上限**：`graph.invoke(..., config={"recursion_limit": 25})`，超限抛 `GraphRecursionError`。
3. **状态预算**：在 State 里记 `attempts`，节点里递增，达到上限强制走 `END` 或回退节点。

<a id="checkpoint"></a>
## 检查点与人在环路
检查点器把每个超级步骤的 State 持久化到 `thread_id` 下，从而支持**断点续跑、人工审批、时间旅行与故障恢复**。

```python
from langgraph.checkpoint.memory import InMemorySaver   # 旧版可用 MemorySaver
from langgraph.types import Command, interrupt

def review(state: State) -> dict:
    decision = interrupt({"question": "是否允许机械臂执行该动作？", "action": state["plan"][-1]})
    return {"approved": decision.get("approve", False)}

graph = builder.compile(checkpointer=InMemorySaver())
config = {"configurable": {"thread_id": "task-42"}}

graph.invoke(inputs, config)                       # 在 interrupt 处暂停
graph.invoke(Command(resume={"approve": True}), config)  # 从断点恢复
```

- `interrupt()` 只能在节点函数内调用，暂停时整个图状态已保存。
- 恢复时必须带同一个 `thread_id`，用 `Command(resume=...)` 传入人工输入。
- 生产环境把 `InMemorySaver` 换成 SQLite / Postgres 检查点器，进程重启后仍可恢复。

<a id="parallel"></a>
## 并行与子图
- **并行分支**：多个节点从同一节点分出，会作为同一超级步骤并发执行，结果按 reducer 合并。
- **`Send` 动态扇出**：状态里有一个列表（如多个候选抓取位姿），可为每项派发同一个节点实例并行处理，再聚合。
- **子图**：把一个编译好的 `StateGraph` 当作节点 `add_node("worker", subgraph)`；适合多智能体中"主管 + 专职智能体"的分层，也方便单独测试与复用。

<a id="debug"></a>
## 调试与可视化
| 目标 | 方法 |
| --- | --- |
| 看拓扑 | `graph.get_graph().draw_mermaid()`（输出 Mermaid 文本）；`draw_mermaid_png()` 需装 `mermaid-py` |
| 看每步增量 | `graph.stream(input, config, stream_mode="updates")` |
| 看中断现场 | `graph.get_state(config)`、`graph.get_state_history(config)` |
| 看调用链 | 开启 LangSmith 追踪（`LANGSMITH_TRACING=true` + API Key） |
| 复现问题 | 固定 `thread_id` 与随机种子，存下每次输入与检查点 |

<a id="resources"></a>
## 资源
- [LangGraph Graph API 概览](https://docs.langchain.com/oss/python/langgraph/graph-api)
- [LangGraph 概念指南（中文）](https://langgraph.org.cn/concepts/low_level/)
- [LangGraph v1 迁移指南](https://docs.langchain.com/oss/python/migrate/langgraph-v1)
- [本模块演示：langgraph_workflow](../demos/langgraph_workflow/README.md)
