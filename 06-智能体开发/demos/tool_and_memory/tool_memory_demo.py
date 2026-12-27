"""interrupt 人工确认 + 检查点线程隔离 + 消息裁剪（CPU、无 API Key）。

运行：python 06-智能体开发/demos/tool_and_memory/tool_memory_demo.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain.messages import trim_messages
from langchain.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from langgraph.types import Command, interrupt
from _fake_model import FakeToolModel

try:
    from langgraph.checkpoint.memory import InMemorySaver
except ImportError:  # 兼容旧版
    from langgraph.checkpoint.memory import MemorySaver as InMemorySaver


@tool
def request_approval(action: str = "grasp") -> str:
    """对高风险动作请求人工批准 request_approval，输入动作名称。"""
    decision = interrupt({"question": f"是否允许执行动作 {action}？", "action": action})
    return "approved" if decision.get("approve") else "rejected"


tools = [request_approval]
model = FakeToolModel().bind_tools(tools)


class State(MessagesState):
    approved: bool


def call_model(state: State) -> dict:
    return {"messages": [model.invoke(state["messages"])]}


def route(state: State) -> Literal["tools", END]:
    return "tools" if getattr(state["messages"][-1], "tool_calls", None) else END


def build_graph(checkpointer=None):
    builder = StateGraph(State)
    builder.add_node("model", call_model)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "model")
    builder.add_conditional_edges("model", route)
    builder.add_edge("tools", "model")
    return builder.compile(checkpointer=checkpointer or InMemorySaver())


def trim_history(messages: list, max_messages: int = 6) -> list:
    """保留 system 与最近若干条，避免上下文无限增长。"""
    return trim_messages(
        messages,
        max_tokens=max_messages,
        strategy="last",
        token_counter=len,
        start_on="human",
        include_system=True,
    )


def run_with_approval(approve: bool = True, thread_id: str = "demo-hitl") -> dict:
    graph = build_graph()
    config = {"configurable": {"thread_id": thread_id}}
    paused = graph.invoke(
        {"messages": [{"role": "user", "content": "请求批准 grasp 动作"}]}, config
    )
    if "__interrupt__" not in paused:
        return paused
    return graph.invoke(Command(resume={"approve": approve}), config)


def thread_isolation() -> tuple[bool, bool]:
    """验证不同 thread_id 的状态彼此隔离。"""
    saver = InMemorySaver()
    graph = build_graph(saver)
    c1 = {"configurable": {"thread_id": "thread-A"}}
    c2 = {"configurable": {"thread_id": "thread-B"}}
    graph.invoke({"messages": [{"role": "user", "content": "请求批准 grasp 动作"}]}, c1)
    n1 = len(graph.get_state(c1).values.get("messages", []))
    n2 = len(graph.get_state(c2).values.get("messages", []))
    return n1 > 0, n2 == 0


if __name__ == "__main__":
    out = run_with_approval(approve=True)
    for msg in out["messages"]:
        print(f"{getattr(msg, 'type', '?')}: {getattr(msg, 'content', '')}")
    print("thread A 有消息 / B 为空：", thread_isolation())
