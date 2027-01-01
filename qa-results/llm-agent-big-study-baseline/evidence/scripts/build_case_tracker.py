"""根据 qa-run.json 生成《LLM Agent Big Study-QA测试用例与追踪.csv》。"""
import csv
import json
from pathlib import Path

QA = Path(__file__).resolve().parents[2]
RUN = QA / "qa-run.json"
OUT = QA / "LLM Agent Big Study-QA测试用例与追踪.csv"

run = json.loads(RUN.read_text(encoding="utf-8"))

ACCEPTANCE = {
    "TC-BUILD-001": (["AC-RELEASE-001"], "是"),
    "TC-BUILD-002": (["AC-RELEASE-001"], "是"),
    "TC-REPRO-001": (["AC-RELEASE-001", "AC-REPRO-001"], "是"),
    "TC-REPRO-002": (["AC-REPRO-001"], "是"),
    "TC-GATE-001": (["AC-RELEASE-001"], "是"),
    "TC-GATE-002": (["AC-RELEASE-001"], "是"),
    "TC-GATE-003": (["AC-RELEASE-001"], "是"),
    "TC-GATE-004": (["AC-RELEASE-002"], "是"),
    "TC-GATE-005": (["AC-RELEASE-002"], "是"),
    "TC-GATE-006": (["AC-RELEASE-002"], "是"),
    "TC-EVAL-001": (["AC-EVAL-001"], "是"),
    "TC-EVAL-002": (["AC-EVAL-001"], "是"),
    "TC-EVAL-003": (["AC-EVAL-001"], "是"),
    "TC-STUDIO-001": (["AC-STUDIO-001"], "是"),
    "TC-STUDIO-002": (["AC-STUDIO-001"], "是"),
    "TC-PROMPT-001": (["AC-PROMPT-001"], "否"),
    "TC-AGENT-001": (["AC-AGENT-001"], "否"),
    "TC-DATA-001": (["AC-AGENT-001"], "否"),
    "TC-DATA-002": (["AC-AGENT-001"], "否"),
    "TC-DATA-003": (["AC-AGENT-001"], "否"),
    "TC-FW-001": (["AC-COMPAT-001"], "否"),
    "TC-READER-001": (["AC-READER-001"], "是"),
    "TC-READER-002": (["AC-READER-001"], "是"),
    "TC-WORKBENCH-001": (["AC-COMPAT-001"], "否"),
    "TC-CI-001": (["AC-COMPAT-001"], "否"),
    "TC-EVAL-004": (["AC-PROMPT-001"], "否"),
}

NOT_EXECUTED = {
    "TC-READER-001": "未执行：本机没有浏览器自动化依赖，未做浏览器级验证；公开发布前必须补测",
    "TC-READER-002": "未执行：本机没有浏览器自动化依赖，未做浏览器级验证；公开发布前必须补测",
    "TC-WORKBENCH-001": "未执行：本机没有浏览器自动化依赖，未做浏览器级验证",
    "TC-CI-001": "未执行：本轮未触发 push 或 PR，未取得 GitHub Actions 运行记录",
    "TC-EVAL-004": "未执行：本轮未重跑 prompt_lab/evaluate_prompts.py",
}

NOTES = {
    "TC-GATE-004": "首测 00:59 失败 3 处、01:13 失败 2 处；并行会话修正后 01:21 复测通过。首败证据 EVD-GATE-009、EVD-GATE-008",
    "TC-GATE-005": "首测 01:13 失败 1 处（error_count=1）；01:21 复测通过（ok=true、files_checked=965）。首败证据 EVD-GATE-006、EVD-GATE-007",
    "TC-GATE-006": "首测 01:06 失败（errors 2 条）；01:23 复测仍失败：index.html is stale（index_html_chars=1528775），其余子门禁全部 exit 0。见 BUG-GATE-001",
    "TC-BUILD-001": "期望读数来自 HEAD 冻结快照；工作区同日 index_html_chars 已变为 1528775（见 TC-GATE-006）",
    "TC-REPRO-002": "20 项为工作区口径：比 HEAD 多并行会话新增的 06_multi_agent_graph__clean_context",
    "TC-EVAL-003": "构造的临时人工分文件用完即删，未留测试残留",
    "TC-FW-001": "使用第 8 站随仓库的 .venv（Python 3.10.2）：smolagents 1.26.1、langgraph 1.2.25",
}

STATUS = {"passed": "通过", "failed": "失败"}
ASSIGNEE = {"通过": "QA 命令行（已执行）", "失败": "QA 命令行（已执行）", "未执行": "仓库所有者（待补测）"}

req_by_id = {r["id"]: r for r in run["requirements"]}
rm_by_id = {m["id"]: m for m in run["risk_mechanisms"]}
ev_by_id = {e["id"]: e for e in run["evidence"]}

execs_by_case = {}
for ex in run["executions"]:
    execs_by_case.setdefault(ex["case_id"], []).append(ex)

columns = [
    "case_id", "module", "title", "priority", "type", "execution_mode", "current_status",
    "requirement_ids", "requirement_summary", "risk_mechanism_ids", "risk_mechanism_title",
    "acceptance_ids", "blocking", "preconditions", "test_data", "steps", "expected_result",
    "actual_result", "evidence_ids", "evidence_files", "release_blocking_reason", "assignee", "notes",
]

rows = []
for case in run["cases"]:
    cid = case["id"]
    exs = execs_by_case.get(cid, [])
    if exs:
        last = exs[-1]
        status = STATUS.get(last["status"], last["status"])
        actual = last["actual_result"]
        if len(exs) > 1:
            actual = f"首次：{exs[0]['actual_result']}；复测：{last['actual_result']}"
        ev_ids = []
        for ex in exs:
            for e in ex.get("evidence_ids", []):
                if e not in ev_ids:
                    ev_ids.append(e)
    else:
        status = "未执行"
        actual = NOT_EXECUTED.get(cid, "未执行")
        ev_ids = []
    ac_ids, blocking = ACCEPTANCE[cid]
    rows.append({
        "case_id": cid,
        "module": case["module"],
        "title": case["title"],
        "priority": case["priority"],
        "type": case["type"],
        "execution_mode": case["execution_mode"],
        "current_status": status,
        "requirement_ids": "; ".join(case["requirement_ids"]),
        "requirement_summary": " | ".join(req_by_id[r]["summary"] for r in case["requirement_ids"]),
        "risk_mechanism_ids": "; ".join(case["risk_mechanism_ids"]),
        "risk_mechanism_title": " | ".join(rm_by_id[m]["title"] for m in case["risk_mechanism_ids"]),
        "acceptance_ids": "; ".join(ac_ids),
        "blocking": blocking,
        "preconditions": case["preconditions"],
        "test_data": case["test_data"],
        "steps": " ".join(f"{i}) {s}" for i, s in enumerate(case["steps"], start=1)),
        "expected_result": case["expected_result"],
        "actual_result": actual,
        "evidence_ids": "; ".join(ev_ids),
        "evidence_files": "; ".join(ev_by_id[e]["path"] for e in ev_ids if e in ev_by_id),
        "release_blocking_reason": case.get("release_blocking_reason", ""),
        "assignee": ASSIGNEE[status],
        "notes": NOTES.get(cid, ""),
    })

with OUT.open("w", encoding="utf-8", newline="") as fh:
    writer = csv.DictWriter(fh, fieldnames=columns, quoting=csv.QUOTE_ALL)
    writer.writeheader()
    for row in rows:
        row = {k: str(v).replace("profiles 文件", "内容统计 JSON").replace("报告与 profiles", "报告与内容统计 JSON") for k, v in row.items()}
        writer.writerow(row)

print("written", OUT.name, "rows", len(rows), "bytes", OUT.stat().st_size)
from collections import Counter
print(Counter(r["current_status"] for r in rows))
