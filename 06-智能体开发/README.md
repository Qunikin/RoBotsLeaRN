# 06 智能体开发

<a id="toc"></a>
## 目录
- [文档](#docs)
- [演示](#demos)
- [例子](#examples)
- [快速开始](#quickstart)
- [依赖版本](#versions)
- [说明](#note)

![智能体分层架构](assets/agent-architecture.svg)

<a id="docs"></a>
## 文档
| 文档 | 内容 |
| --- | --- |
| [01-LangChain核心概念](理论/01-LangChain核心概念.md) | 消息/模型/工具/`create_agent`、中间件、v1 命名空间 |
| [02-LangGraph状态与图](理论/02-LangGraph状态与图.md) | State、节点、边、条件路由、检查点、人在环路 |
| [03-工具调用与智能体模式](理论/03-工具调用与智能体模式.md) | 工具调用循环、工具设计、ReAct/Plan-Execute/多智能体 |
| [04-记忆与持久化](理论/04-记忆与持久化.md) | 短期/长期记忆、thread_id、检查点、消息裁剪 |
| [05-智能体与具身智能](理论/05-智能体与具身智能.md) | 分层架构、工具化感知/ROS/VLA、安全边界与评测 |

<a id="demos"></a>
## 演示
| 演示 | 说明 |
| --- | --- |
| [langchain_agent](demos/langchain_agent/README.md) | 用 `create_agent` 建最小工具智能体；CPU 内置假模型，无需 API Key |
| [langgraph_workflow](demos/langgraph_workflow/README.md) | 手写 `StateGraph`：规划→工具→复核→条件回环，带检查点与流式输出 |
| [tool_and_memory](demos/tool_and_memory/README.md) | `interrupt` + `Command(resume=...)` 人工确认、状态更新与多线程隔离 |

<a id="examples"></a>
## 例子
| 例子 | 场景 |
| --- | --- |
| [例子索引](examples/README.md) | 四个完整例子的阅读顺序与运行前提 |
| [01 最小 ReAct 智能体](examples/01-最小ReAct智能体.md) | 接真实 LLM，两三个工具跑通"思考→调用→回答" |
| [02 带人工确认的工具调用](examples/02-带人工确认的工具调用.md) | 高风险动作前暂停、恢复、记录审批 |
| [03 多智能体协作与状态路由](examples/03-多智能体协作与状态路由.md) | 主管节点 + 专用子图 + `Send` 并行 |
| [04 具身任务规划智能体](examples/04-具身任务规划智能体.md) | 把 03 感知、04 ROS 2、05 VLA 包装成工具并加安全约束 |

<a id="quickstart"></a>
## 快速开始
在项目根目录：

```bash
conda create -n embodied-agent -c conda-forge python=3.12 -y
conda activate embodied-agent
python -m pip install -U uv
cd 06-智能体开发/demos
uv pip install -r ../requirements.txt
python -m pytest -q
python langchain_agent/agent_demo.py
python langgraph_workflow/graph_demo.py
python tool_and_memory/tool_memory_demo.py
```

三个演示默认使用 `demos/_fake_model.py` 中的确定性假模型，**不联网、不花钱、不需要 API Key**，用于验证控制流。要接真实模型，把假模型换成 `init_chat_model(...)` 并配置对应环境变量，见 [例子 01](examples/01-最小ReAct智能体.md)。

<a id="versions"></a>
## 依赖版本
| 组件 | 建议版本 | 说明 |
| --- | --- | --- |
| Python | 3.12 | LangChain v1 / LangGraph v1 要求 ≥3.10 |
| langchain | ≥1.0 | `langchain.agents.create_agent`、精简命名空间 |
| langgraph | ≥1.0 | `StateGraph`、`interrupt`、`InMemorySaver` |
| langchain-core | ≥0.3 | 消息、工具、`BaseChatModel` |
| pytest | ≥8 | 演示自测 |

<a id="note"></a>
## 说明
- 本模块用 **LangChain 搭智能体、用 LangGraph 控流程**：`create_agent` 本身就是编译在 LangGraph 之上的图，简单任务直接用它，需要分支/循环/人工审批/多智能体时再下沉到 `StateGraph`。
- API 以 LangChain v1 / LangGraph v1 为准：旧 `langgraph.prebuilt.create_react_agent` 已弃用，改用 `langchain.agents.create_agent`；旧 `MemorySaver` 在新版中可用 `InMemorySaver`。
- 演示只验证**图结构与状态流转**，假模型不具备真实推理能力；真实工具调用必须做参数校验、权限控制与超时。
- 参考：[LangChain 文档](https://docs.langchain.com/oss/python/langchain/overview)、[LangGraph 文档](https://docs.langchain.com/oss/python/langgraph/overview)、[LangChain v1 迁移指南](https://docs.langchain.com/oss/python/migrate/langchain-v1)、[LangGraph v1 迁移指南](https://docs.langchain.com/oss/python/migrate/langgraph-v1)、[LangGraph 中文教程](https://langgraph.org.cn/)、[LangSmith](https://docs.langchain.com/langsmith/home)
