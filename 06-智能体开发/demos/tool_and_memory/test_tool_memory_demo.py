"""tool_and_memory 的单元测试。"""
from tool_memory_demo import run_with_approval, thread_isolation, trim_history
from langchain.messages import HumanMessage, SystemMessage


def test_interrupt_and_resume():
    out = run_with_approval(approve=True)
    contents = [str(getattr(m, "content", "")) for m in out["messages"]]
    assert any("approved" in c for c in contents)
    assert "[fake]" in out["messages"][-1].content


def test_thread_isolation():
    has_messages_a, is_empty_b = thread_isolation()
    assert has_messages_a is True and is_empty_b is True


def test_trim_history_keeps_system():
    msgs = [SystemMessage(content="规则")] + [HumanMessage(content=f"第{i}句") for i in range(10)]
    trimmed = trim_history(msgs, max_messages=4)
    assert trimmed[0].content == "规则"
    assert len(trimmed) <= 4
