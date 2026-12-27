"""langchain_agent 的单元测试。"""
from agent_demo import run, summarize


def test_tool_loop_completes():
    result = run("帮我查询 joint_1 的 joint_limit")
    lines = summarize(result)
    assert result["task_id"] == "t-001"
    assert any("tool_calls=['lookup_joint_limit']" in line for line in lines)
    assert any("ToolMessage" in line and "-120" in line for line in lines)
    assert "[fake]" in result["messages"][-1].content
