# 例子 01：最小 ReAct 智能体

目标：用 LangChain v1 的 `create_agent` 建一个能查资料、能做简单计算的智能体，观察"推理 → 调工具 → 再推理"的完整轨迹。

## 完整代码

```python
# min_react_agent.py
from langchain.agents import AgentState, create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool

@tool
def get_paper_info(title: str) -> str:
    """按标题查论文元信息（示例用本地字典，可换成 00 章的检索接口）。"""
    db = {
        "SmolVLA": "SmolVLA: Efficient Vision-Language-Action Models, 2025, arXiv:2506.01844",
        "RT-2": "RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control, 2023",
    }
    return db.get(title, f"未收录：{title}")

@tool
def celsius_to_fahrenheit(c: float) -> float:
    """把摄氏温度转换为华氏温度。"""
    return round(c * 9 / 5 + 32, 2)

class AssistantState(AgentState):
    user_id: str

agent = create_agent(
    model=init_chat_model("openai:gpt-4o-mini"),
    tools=[get_paper_info, celsius_to_fahrenheit],
    system_prompt="你是学习助手；涉及论文信息必须先调用 get_paper_info，不要凭记忆编造。",
    state_schema=AssistantState,
)

if __name__ == "__main__":
    out = agent.invoke(
        {"messages": [{"role": "user", "content": "查一下 SmolVLA 论文信息，并把 25 摄氏度换算成华氏度"}],
         "user_id": "u-001"},
        config={"configurable": {"thread_id": "session-001"}},
    )
    for msg in out["messages"]:
        print(f"--- {msg.type} ---")
        print(msg.content or getattr(msg, "tool_calls", None))
```

## 运行

```bash
export OPENAI_API_KEY="sk-..."
python min_react_agent.py
```

## 预期轨迹

```text
human  : 查一下 SmolVLA 论文信息，并把 25 摄氏度换算成华氏度
ai     : tool_calls=[get_paper_info(title="SmolVLA"), celsius_to_fahrenheit(c=25)]
tool   : SmolVLA: Efficient Vision-Language-Action Models, 2025, arXiv:2506.01844
tool   : 77.0
ai     : SmolVLA 是 2025 年的 VLA 模型（arXiv:2506.01844）；25°C = 77.0°F。
```

## 关键点拆解

| 步骤 | 为什么这样写 |
| --- | --- |
| `system_prompt` 要求"先查再答" | 抑制参数记忆幻觉，把事实性内容锚定到工具输出 |
| docstring 写清用途 | 模型只读得到工具 name/description/参数 schema |
| `AgentState` 子类 | 加业务字段 `user_id`，下游节点/中间件可直接访问 |
| `thread_id` | 后续同会话再调用时自动带上历史消息 |

## 练习
1. 给 `get_paper_info` 加一个不存在的标题，看模型如何处理"未收录"。
2. 加一个 `max_search` 计数，超过 3 次工具调用后强制停止。
3. 用 `agent.stream(..., stream_mode="updates")` 打印每一步增量。
