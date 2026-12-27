# langgraph_workflow：显式状态图与条件路由

不用 `create_agent` 的封装，手写 `StateGraph`，把**规划、模型/工具循环、结果复核、终止条件**都显式画出来。

## 运行

```bash
cd 06-智能体开发/demos
python langgraph_workflow/graph_demo.py
python -m pytest -q langgraph_workflow
```

## 图结构

```text
START → planner → model ──(有 tool_calls)──→ tools ──┐
                    │                                 │
                    └──(无 tool_calls)──→ verify ─────┘
                                             │
                              verified 或 attempts≥3 → END
                              否则 → model（重规划）
```

## 看什么

| 代码位置 | 对应概念 |
| --- | --- |
| `class State(MessagesState)` | 在预置 `messages` 上扩展 `plan`/`attempts`/`verified` |
| `planner` 返回字典 | 节点只返回增量更新，由 reducer 合并 |
| `add_conditional_edges` | 条件路由与循环；`verify` 用 `attempts` 兜底防死循环 |
| `ToolNode(tools)` | 执行 `AIMessage.tool_calls` 并回写 `ToolMessage` |
| `compile(checkpointer=InMemorySaver())` | 编译并开启持久化，配合 `thread_id` 可断点续跑 |
| `stream(..., stream_mode="updates")` | 逐节点观察写入的增量 |

## 下一步
- 在 `verify` 前插入 `interrupt(...)`，见 [tool_and_memory](../tool_and_memory/README.md)。
- 接真实模型：把 `FakeToolModel().bind_tools(tools)` 换成 `init_chat_model(...).bind_tools(tools)`。
