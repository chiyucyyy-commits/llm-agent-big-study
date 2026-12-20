import argparse
import json
from typing import Any

from smolagents import ToolCallingAgent, tool
from smolagents.models import ChatMessage, ChatMessageToolCall, ChatMessageToolCallFunction, MessageRole, Model, TokenUsage


@tool
def search_policy(query: str) -> str:
    """检索政策库并返回最相关的一条政策摘要。

    Args:
        query: 检索词，例如城市与人群。
    """
    if "南昌" in query:
        return "南昌 2026 应届生落户政策：本科及以上可直接申请，需毕业两年内。"
    return "未检索到相关政策。"


class ScriptedModel(Model):
    def __init__(self):
        super().__init__(model_id="scripted-smolagents")
        self.calls = 0
        self.seen_tools = []

    def generate(self, messages, stop_sequences=None, response_format=None, tools_to_call_from=None, **kwargs):
        self.calls += 1
        self.seen_tools = [t.name for t in (tools_to_call_from or [])]
        if self.calls == 1:
            call = ChatMessageToolCall(
                function=ChatMessageToolCallFunction(
                    name="search_policy",
                    arguments={"query": "南昌 应届生 落户 政策"},
                    description=None,
                ),
                id="call_1",
                type="function",
            )
            return ChatMessage(role=MessageRole.ASSISTANT, content="", tool_calls=[call], token_usage=TokenUsage(input_tokens=120, output_tokens=24))
        call = ChatMessageToolCall(
            function=ChatMessageToolCallFunction(
                name="final_answer",
                arguments={"answer": "依据 search_policy 结果：南昌 2026 应届生落户要求本科及以上、毕业两年内可申请。"},
                description=None,
            ),
            id="call_2",
            type="function",
        )
        return ChatMessage(role=MessageRole.ASSISTANT, content="", tool_calls=[call], token_usage=TokenUsage(input_tokens=180, output_tokens=32))


def run():
    model = ScriptedModel()
    agent = ToolCallingAgent(tools=[search_policy], model=model, max_steps=4, verbosity_level=-1)
    result = agent.run("南昌应届生落户政策是什么？请给出来源工具名。")
    steps = []
    for step in agent.memory.steps:
        steps.append({
            "type": type(step).__name__,
            "step_number": getattr(step, "step_number", None),
            "tool_calls": [tc.name for tc in getattr(step, "tool_calls", [])] if getattr(step, "tool_calls", None) else [],
            "observations": getattr(step, "observations", None),
            "has_error": getattr(step, "error", None) is not None,
        })
    out = {
        "framework": "smolagents",
        "version": "1.26.1",
        "fixed_commit": "8c31c0f02d0872039df52edfb39f54badbc5a2d7",
        "model_calls": model.calls,
        "tools_exposed_to_model": model.seen_tools,
        "steps": steps,
        "final_answer": result,
        "framework_did_for_you": ["组装 system prompt 与工具 schema", "解析 tool_calls 并路由到工具", "写入 ActionStep 记忆与 token 统计", "处理 final_answer 终止"],
        "what_you_paid": ["必须适配 ChatMessage/ToolCall 数据模型", "默认日志与步骤对象带来额外依赖", "调试路径经过多层流式生成器"],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        model = ScriptedModel()
        agent = ToolCallingAgent(tools=[search_policy], model=model, max_steps=4, verbosity_level=-1)
        result = agent.run("南昌应届生落户政策是什么？")
        assert "南昌" in result and model.calls == 2 and "final_answer" in model.seen_tools
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()