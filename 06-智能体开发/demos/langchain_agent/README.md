# langchain_agent：最小工具智能体

用 LangChain v1 的 `create_agent` 跑通"模型 → 工具 → 模型 → 最终回答"闭环，并演示自定义 `AgentState` 字段。

## 运行

```bash
cd 06-智能体开发/demos
python langchain_agent/agent_demo.py
python -m pytest -q langchain_agent
```

无需 API Key、无需联网：`_fake_model.py` 按关键词路由工具，只验证控制流与状态结构。

## 看什么

```text
HumanMessage: 帮我查询 joint_1 的 joint_limit
AIMessage:     tool_calls=['lookup_joint_limit']
ToolMessage:   joint_1 安全范围：(-120, 120)
AIMessage:     [fake] 工具 lookup_joint_limit 返回：...；据此给出最终答复。
```

| 代码位置 | 对应概念 |
| --- | --- |
| `@tool` | 工具 schema 来自函数签名与 docstring |
| `TaskState(AgentState)` | 自定义状态字段（TypedDict 风格） |
| `create_agent(...)` | 预构建 ReAct 循环，底层是 LangGraph 图 |
| `config={"configurable": {"thread_id": ...}}` | 会话标识，配合检查点器可续跑 |

## 换成真实模型

把 `model=FakeToolModel()` 换成：

```python
from langchain.chat_models import init_chat_model
model = init_chat_model("openai:gpt-4o-mini")   # 需设置 OPENAI_API_KEY
```

完整真实模型示例见 [例子 01](../../examples/01-最小ReAct智能体.md)。
