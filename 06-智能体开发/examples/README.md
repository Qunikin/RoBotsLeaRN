# 例子索引

`demos/` 里的三个演示用假模型验证控制流；这里的四个例子给出**贴近真实使用**的代码骨架，按难度递进，可直接复制到自己的项目里改。

| 例子 | 核心 API | 需要真实 LLM？ | 场景 |
| --- | --- | --- | --- |
| [01 最小 ReAct 智能体](01-最小ReAct智能体.md) | `create_agent`、`@tool`、`init_chat_model` | 是 | 两三个工具跑通完整闭环 |
| [02 带人工确认的工具调用](02-带人工确认的工具调用.md) | `interrupt`、`Command(resume=...)` | 是 | 危险动作前暂停等审批 |
| [03 多智能体协作与状态路由](03-多智能体协作与状态路由.md) | `StateGraph` 子图、`Send` | 是 | 主管 + 专职智能体并行 |
| [04 具身任务规划智能体](04-具身任务规划智能体.md) | 工具化 03/04/05 章模块 + 安全护栏 | 是 | 长时序机器人任务 |

阅读顺序建议：先跑通 [01](01-最小ReAct智能体.md)，再对照 [理论 02](../理论/02-LangGraph状态与图.md) 读 [02](02-带人工确认的工具调用.md) 与 [03](03-多智能体协作与状态路由.md)，最后看 [04](04-具身任务规划智能体.md) 如何与本项目其他章节衔接。

## 公共环境准备

```bash
conda activate embodied-agent
uv pip install --python "$CONDA_PREFIX/bin/python" -r 06-智能体开发/requirements.txt
# 以 OpenAI 兼容接口为例（也可换 Anthropic / DeepSeek / 本地 Ollama）
export OPENAI_API_KEY="sk-..."
```

> 所有例子中的 `init_chat_model("openai:gpt-4o-mini")` 可按供应商替换；国内网络或离线场景可用 `init_chat_model("ollama:qwen2.5:7b")` 等本地模型。
