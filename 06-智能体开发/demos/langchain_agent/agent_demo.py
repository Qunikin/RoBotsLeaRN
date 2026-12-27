"""最小 LangChain v1 create_agent 演示（CPU、无 API Key）。

运行：python 06-智能体开发/demos/langchain_agent/agent_demo.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain.agents import AgentState, create_agent
from langchain.tools import tool
from _fake_model import FakeToolModel


@tool
def lookup_joint_limit(joint_name: str = "joint_1") -> str:
    """查询关节安全角度范围 joint_limit，输入关节名。"""
    limits = {"joint_1": (-120, 120), "joint_2": (-90, 90)}
    return f"{joint_name} 安全范围：{limits.get(joint_name, '未知关节')}"


@tool
def add(a: int = 0, b: int = 0) -> str:
    """计算两个整数之和 add。"""
    return str(a + b)


class TaskState(AgentState):
    task_id: str


def build_agent():
    return create_agent(
        model=FakeToolModel(),
        tools=[lookup_joint_limit, add],
        system_prompt="你是机器人任务助手，回答简洁，先查工具再回答。",
        state_schema=TaskState,
    )


def run(question: str = "帮我查询 joint_1 的 joint_limit") -> dict:
    agent = build_agent()
    return agent.invoke(
        {"messages": [{"role": "user", "content": question}], "task_id": "t-001"},
        config={"configurable": {"thread_id": "demo-lc"}},
    )


def summarize(result: dict) -> list[str]:
    """按顺序列出消息类型与内容摘要，便于观察工具调用闭环。"""
    lines = []
    for msg in result["messages"]:
        kind = type(msg).__name__
        calls = getattr(msg, "tool_calls", None) or []
        extra = f" tool_calls={[c['name'] for c in calls]}" if calls else ""
        lines.append(f"{kind}: {str(getattr(msg, 'content', ''))}{extra}")
    return lines


if __name__ == "__main__":
    out = run()
    print("task_id =", out["task_id"])
    for line in summarize(out):
        print(line)
