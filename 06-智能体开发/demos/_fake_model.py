"""确定性假模型：让本章演示在无 API Key、无网络、CPU 环境下跑通完整控制流。

它只做两件事：
1. 收到 HumanMessage 时，按关键词选一个已绑定工具，发出 AIMessage(tool_calls=[...])；
2. 收到 ToolMessage 时，把工具结果整理成最终回答，结束循环。

不要把它当作真实 LLM 使用；接真实模型见 examples/01-最小ReAct智能体.md。
"""
from __future__ import annotations

import re
from typing import Any, Optional

from langchain_core.callbacks import CallbackManagerForLLMRun
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class FakeToolModel(BaseChatModel):
    """按关键词路由到工具的假聊天模型（仅用于教学与单元测试）。"""

    bound_tools: list[Any] = []
    prefix: str = "[fake]"

    @property
    def _llm_type(self) -> str:
        return "fake-tool-model"

    def bind_tools(self, tools: Any, **kwargs: Any) -> "FakeToolModel":
        return self.model_copy(update={"bound_tools": list(tools)})

    @staticmethod
    def _pick_tool(user_text: str, tools: list[Any]) -> Any:
        if not tools:
            return None
        text = user_text.lower()
        for tool in tools:
            name = getattr(tool, "name", "")
            if name and name.lower() in text:
                return tool
            desc = getattr(tool, "description", "") or ""
            for token in re.split(r"[\s，。、：:；;（）()\[\]/,-]+", desc.lower()):
                if len(token) >= 2 and token in text:
                    return tool
                # 中文按 2 字滑窗匹配，容忍「扫描目标」vs「扫描并抓取」这类改写
                if re.search(r"[\u4e00-\u9fff]", token):
                    if any(token[i:i + 2] in text for i in range(len(token) - 1)):
                        return tool
        return tools[0] if len(tools) == 1 else None

    @staticmethod
    def _pick_args(tool: Any, user_text: str) -> dict[str, Any]:
        props = getattr(tool, "args", {}) or {}
        numbers = re.findall(r"-?\d+(?:\.\d+)?", user_text)
        idx = 0
        args: dict[str, Any] = {}
        for key, schema in props.items():
            schema = schema or {}
            kind = schema.get("type")
            if kind in ("integer", "number") and idx < len(numbers):
                args[key] = int(numbers[idx]) if kind == "integer" else float(numbers[idx])
                idx += 1
            elif "default" in schema:
                args[key] = schema["default"]
            elif kind == "string":
                args[key] = user_text[:40]
        return args

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: Optional[list[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> ChatResult:
        last = messages[-1]
        if isinstance(last, ToolMessage):
            content = f"{self.prefix} 工具 {last.name} 返回：{last.content}；据此给出最终答复。"
            return ChatResult(generations=[ChatGeneration(message=AIMessage(content=content))])

        user_text = ""
        for msg in reversed(messages):
            if isinstance(msg, HumanMessage):
                user_text = str(msg.content)
                break

        tool = self._pick_tool(user_text, self.bound_tools)
        if tool is None:
            return ChatResult(
                generations=[ChatGeneration(message=AIMessage(content=f"{self.prefix} 已收到：{user_text}"))]
            )

        call = {
            "name": tool.name,
            "args": self._pick_args(tool, user_text),
            "id": "fake_call_1",
            "type": "tool_call",
        }
        return ChatResult(
            generations=[ChatGeneration(message=AIMessage(content="", tool_calls=[call]))]
        )
