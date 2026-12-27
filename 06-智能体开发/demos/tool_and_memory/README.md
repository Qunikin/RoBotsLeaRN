# tool_and_memory：人工确认、检查点与消息裁剪

演示三件工程上最常需要的"智能体护栏"：危险动作前暂停、按 `thread_id` 隔离状态、限制上下文长度。

## 运行

```bash
cd 06-智能体开发/demos
python tool_and_memory/tool_memory_demo.py
python -m pytest -q tool_and_memory
```

## 看什么

```text
HumanMessage → AIMessage(tool_calls=['request_approval']) → interrupt(...) 暂停
    ↓ Command(resume={"approve": True})
ToolMessage("approved") → AIMessage(最终答复)
```

| 代码位置 | 对应概念 |
| --- | --- |
| `interrupt({...})` | 在节点/工具中暂停并保存现场 |
| `Command(resume={"approve": True})` | 用同一个 `thread_id` 从断点恢复 |
| `InMemorySaver` + `thread_id` | 每个会话状态隔离；生产换成 SQLite/Postgres |
| `trim_messages(..., start_on="human")` | 裁剪历史，避免破坏工具调用与结果的配对 |

## 注意
- `interrupt()` 之后不要用 `graph.invoke(新输入)` 直接"继续"，要用 `Command(resume=...)`。
- 人工审批只是最后一道闸门，**关节限位、工作空间边界、急停必须独立于智能体链路**。
