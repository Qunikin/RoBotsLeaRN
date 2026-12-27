"""langgraph_workflow 的单元测试。"""
from graph_demo import run, stream_trace


def test_graph_terminates_and_verifies():
    result = run("扫描并抓取 pill")
    assert result["plan"][0] == "扫描目标"
    assert result["verified"] is True
    assert result["attempts"] >= 1
    assert result["messages"][-1].content


def test_stream_reports_nodes():
    nodes = stream_trace("扫描并抓取 pill")
    assert "planner" in nodes
    assert "model" in nodes
    assert "tools" in nodes
    assert "verify" in nodes
