import argparse
import json
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph


class State(TypedDict, total=False):
    query: str
    llm_calls: int
    tool_calls: int
    pending_tool: str
    tool_result: str
    answer: str


def agent_node(state: State) -> State:
    calls = state.get("llm_calls", 0) + 1
    if calls == 1:
        return {"llm_calls": calls, "pending_tool": "search_policy"}
    if state.get("tool_result"):
        return {"llm_calls": calls, "pending_tool": "", "answer": "依据工具结果：南昌 2026 应届生落户要求本科及以上、毕业两年内可申请。"}
    return {"llm_calls": calls, "pending_tool": "search_policy"}


def tool_node(state: State) -> State:
    query = state.get("query", "")
    result = "南昌 2026 应届生落户政策：本科及以上可直接申请，需毕业两年内。" if "南昌" in query else "未检索到相关政策。"
    return {"tool_calls": state.get("tool_calls", 0) + 1, "tool_result": result, "pending_tool": ""}


def route(state: State) -> str:
    return "tools" if state.get("pending_tool") else END


def build_graph():
    graph = StateGraph(State)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", route, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph


def looping_graph():
    graph = StateGraph(State)
    graph.add_node("agent", lambda s: {"llm_calls": s.get("llm_calls", 0) + 1, "pending_tool": "search_policy"})
    graph.add_node("tools", tool_node)
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", route, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph.compile()


def run():
    checkpointer = InMemorySaver()
    app = build_graph().compile(checkpointer=checkpointer)
    config = {"configurable": {"thread_id": "demo-thread-1"}, "recursion_limit": 10}
    snapshots = []
    for snapshot in app.stream({"query": "南昌 应届生 落户 政策"}, config=config, stream_mode="values"):
        snapshots.append({k: snapshot[k] for k in sorted(snapshot.keys())})
    final_state = app.get_state(config).values
    recursion_limit = None
    try:
        looping_graph().invoke({"query": "南昌"}, {"recursion_limit": 4})
    except GraphRecursionError as exc:
        recursion_limit = {"error": type(exc).__name__, "message": str(exc).splitlines()[0][:120]}
    out = {
        "framework": "langgraph",
        "version": "1.2.25",
        "note": "计划核对的 1.3.5 在 PyPI 与镜像均不可得，实际安装并运行 1.2.25。",
        "stream_snapshots": snapshots,
        "checkpoint_final_state": {k: final_state[k] for k in sorted(final_state.keys())},
        "checkpoint_threads": list(checkpointer.storage.keys()),
        "recursion_limit_stop": recursion_limit,
        "framework_did_for_you": ["显式状态图与条件边", "checkpointer 持久化每一步状态", "recursion_limit 作为内置停止条件"],
        "what_you_paid": ["节点契约与状态合并需要自己建模", "checkpoint 体积与序列化成本", "错误仍会在节点函数内冒泡"],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        app = build_graph().compile(checkpointer=InMemorySaver())
        final = app.invoke({"query": "南昌"}, {"configurable": {"thread_id": "t"}, "recursion_limit": 10})
        assert final["llm_calls"] == 2 and final["tool_calls"] == 1 and "南昌" in final["answer"]
        try:
            looping_graph().invoke({"query": "南昌"}, {"recursion_limit": 4})
            raise AssertionError("expected recursion error")
        except GraphRecursionError:
            pass
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()