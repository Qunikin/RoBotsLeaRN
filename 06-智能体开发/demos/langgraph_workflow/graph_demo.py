"""手写 LangGraph StateGraph：规划 → 模型/工具循环 → 复核 → 条件结束。

运行：python 06-智能体开发/demos/langgraph_workflow/graph_demo.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain.messages import ToolMessage
from langchain.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from _fake_model import FakeToolModel

try:
    from langgraph.checkpoint.memory import InMemorySaver
except ImportError:  # 兼容旧版
    from langgraph.checkpoint.memory import MemorySaver as InMemorySaver


@tool
def scan_target() -> str:
    """扫描目标 scan_target，返回候选目标的 JSON 摘要。"""
    return '[{"label": "pill", "score": 0.96}]'


@tool
def grasp(target: str = "pill") -> str:
    """执行抓取 grasp，输入目标名称。"""
    return f"grasped {target}"


tools = [scan_target, grasp]
model = FakeToolModel().bind_tools(tools)


class State(MessagesState):
    plan: list[str]
    attempts: int
    verified: bool


def planner(state: State) -> dict:
    return {"plan": ["扫描目标", "核对候选", "执行抓取"], "attempts": 0, "verified": False}


def call_model(state: State) -> dict:
    return {"messages": [model.invoke(state["messages"])]}


def route_model(state: State) -> Literal["tools", "verify"]:
    return "tools" if getattr(state["messages"][-1], "tool_calls", None) else "verify"


def verify(state: State) -> dict:
    ok = any("pill" in str(m.content) for m in state["messages"] if isinstance(m, ToolMessage))
    return {"verified": ok, "attempts": state["attempts"] + 1}


def route_review(state: State) -> Literal["model", END]:
    if state["verified"] or state["attempts"] >= 3:
        return END
    return "model"


def build_graph():
    builder = StateGraph(State)
    builder.add_node("planner", planner)
    builder.add_node("model", call_model)
    builder.add_node("tools", ToolNode(tools))
    builder.add_node("verify", verify)

    builder.add_edge(START, "planner")
    builder.add_edge("planner", "model")
    builder.add_conditional_edges("model", route_model)
    builder.add_edge("tools", "model")
    builder.add_conditional_edges("verify", route_review)
    return builder.compile(checkpointer=InMemorySaver())


def run(question: str = "扫描并抓取 pill") -> dict:
    graph = build_graph()
    config = {"configurable": {"thread_id": "demo-lg"}}
    return graph.invoke({"messages": [{"role": "user", "content": question}]}, config)


def stream_trace(question: str = "扫描并抓取 pill") -> list[str]:
    """用 stream_mode='updates' 观察每个节点完成后写入的状态增量。"""
    graph = build_graph()
    config = {"configurable": {"thread_id": "demo-lg-stream"}}
    return [next(iter(chunk)) for chunk in graph.stream(
        {"messages": [{"role": "user", "content": question}]},
        config,
        stream_mode="updates",
    )]


if __name__ == "__main__":
    result = run()
    print("plan =", result["plan"])
    print("verified =", result["verified"], "attempts =", result["attempts"])
    for msg in result["messages"]:
        print(f"{getattr(msg, 'type', '?')}: {getattr(msg, 'content', '')}")
    print("stream nodes =", stream_trace())
