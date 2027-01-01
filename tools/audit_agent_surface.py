#!/usr/bin/env python3
"""面向 Agent 的指令面审计与数字承诺对账。

- 清单：所有面向 Agent / 读者的文本文件与字节数，按类别汇总并核对预算。
- 对账：README、prompt_lab、首页模板与 index.html 里的数字承诺必须等于实际数据。
- 引用：文档里点名的仓库内路径必须存在；未登记的 Markdown 直接报错。
- 合同：research/**/evidence.json 的每条证据必须有 id/claim/confidence/authority/source/status。
- 准入：常驻 Agent 规则文件（AGENTS.md、CLAUDE.md）合计 ≤ 2,048 B；每份 SKILL.md ≤ 32 KB。
- 预算政策（L05 / PR-2）：用量 ≥90% 时在 warnings 输出余量告警，`--check` 摘要输出 `headroom_ratio`（余量占比）。
  上调 BUDGETS 任意一项，必须在 BUDGET_RAISES 追加一条记录并写清三要素：
  ① `compressed`：上调前已压缩/移出什么；② `user_consent`：用户同意原话与日期（含「同意/批准/接受」）；
  ③ `changelog`：CHANGELOG 条目路径或标题，写明「为何不能压缩」。缺任一要素、或 BUDGETS 与末条记录不一致 → 报错。
  政策生效（2027-01-01 18:00）前的历史上调以 `legacy: true` 留档，不追认三要素，也不得作为再次上调的先例。
  CHANGELOG 模板：
  `- 预算：<键> <旧值> → <新值> B；已压缩/移出：<…>；用户同意：<原话/日期>；为何不能压缩：<…>；余量：<旧%> → <新%>`

用法：
  python -X utf8 tools/audit_agent_surface.py --check
  python -X utf8 tools/audit_agent_surface.py --report
"""
import argparse
import datetime as _dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORE_PARTS = {".git", ".venv", ".ctx", "__pycache__", "node_modules", ".pytest_cache"}

ROOT_NAV = [
    "README.md", "docs/capabilities.md", "docs/roadmap.md", "docs/external_landscape.md",
    "docs/sources.md", "docs/misconceptions.md", "docs/known_uncertainties.md", "docs/coverage-gap.md",
]
AGENT_RULE_GLOBS = [
    "AGENTS.md", "CLAUDE.md",
    ".cursor/rules/**/*.md", ".cursor/rules/**/*.mdc",
    ".agents/skills/**/SKILL.md", ".claude/skills/**/SKILL.md",
    ".kimi-code/**/*.md", ".codeartsdoer/**/*.md", ".workbuddy-ai/**/*.md",
    ".superpowers/**/*.md", ".loomy/**/*.md", ".dsh/**/*.md",
]
UNBUDGETED_AGENT_DIRS = [
    ".kimi-code", ".codeartsdoer", ".workbuddy-ai", ".superpowers", ".loomy", ".dsh", ".gitnexus",
]
BUDGETS = {
    "常驻 Agent 规则文件合计": 2048,
    "单份 SKILL.md": 32768,
    "README.md": 16384,
    "docs/sources.md": 65536,
    "docs/external_landscape.md": 40960,
    "docs/known_uncertainties.md": 65536,
    "research 单篇文档": 65536,
    "内嵌 Markdown 合计": 2200000,
}
PATH_PREFIXES = ("tools/", "prompt_lab/", "stations/", "eval/", "data/", "evidence/", "research/", "human/", "agent/", "examples/")
BUDGET_WARN_RATIO = 0.90
BUDGET_CONSENT_WORDS = ("同意", "批准", "接受", "拍板", "ok", "OK")
BUDGET_RAISES = {
    "内嵌 Markdown 合计": [
        {"to": 2200000, "legacy": True, "note": "2027-01-01 D10 拍板：原全仓 Markdown 预算（3,200,000 B，余 731 B）因计入非内嵌归档（research/audits/qa-results 等 1.34 MB）屡触顶；按非内嵌口径拆分，内嵌学习文档单列硬预算 2,200,000 B（当前 ~1.86 MB），非内嵌归档保留单篇 65,536 B 上限并输出可观测字节数，后续上调须严格执行 L05 三要素"},
    ],
}
AGENT_EVAL_CAPS = {"reasoning", "tool-use", "memory-and-state", "io-schema", "error-handling"}
AGENT_EVAL_CHECKS = {"status_and_terms", "json_keys"}
CONFIDENCE = {"observed", "derived", "inferred"}
AUTHORITY = {"primary", "secondary", "local-measure", "user-provided"}


def skipped(path: Path) -> bool:
    return any(part in IGNORE_PARTS for part in path.parts)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def all_files():
    return sorted(p for p in ROOT.rglob("*") if p.is_file() and not skipped(p))


def markdown_files():
    return [p for p in all_files() if p.suffix.lower() == ".md"]


def category_of(rel_path: str) -> str:
    if rel_path in ROOT_NAV:
        return "核心导航文档"
    if rel_path == "CHANGELOG.md":
        return "更新记录"
    name = Path(rel_path).name
    if name in {"AGENTS.md", "CLAUDE.md", "SKILL.md"} or rel_path.startswith(
        (".cursor/", ".agents/", ".claude/", ".kimi-code/", ".codeartsdoer/",
         ".workbuddy-ai/", ".superpowers/", ".loomy/", ".dsh/")
    ):
        return "Agent 规则"
    if rel_path.startswith("prompt_lab/"):
        return "提示词库"
    if rel_path.startswith("human/") or rel_path.startswith("examples/"):
        return "双轨入口与示例"
    if rel_path.startswith("agent/"):
        return "Agent 轨道契约"
    if rel_path.startswith("stations/"):
        return "十站讲义与题库"
    if rel_path.startswith("eval/"):
        return "评测"
    if rel_path.startswith("research/"):
        return "调研"
    if rel_path.startswith("gates/"):
        return "门禁"
    return "其他"


def collect_inventory():
    rows = []
    for p in all_files():
        if p.suffix.lower() not in {".md", ".mdc"}:
            continue
        r = rel(p)
        rows.append({"path": r, "bytes": p.stat().st_size, "category": category_of(r)})
    by_cat = Counter()
    bytes_by_cat = Counter()
    for row in rows:
        by_cat[row["category"]] += 1
        bytes_by_cat[row["category"]] += row["bytes"]
    return rows, by_cat, bytes_by_cat


def collect_agent_surfaces():
    found = {}
    for pattern in AGENT_RULE_GLOBS:
        for p in ROOT.glob(pattern):
            if p.is_file() and not skipped(p):
                found[rel(p)] = p.stat().st_size
    unbudgeted = {}
    for name in UNBUDGETED_AGENT_DIRS:
        d = ROOT / name
        if d.exists():
            files = [p for p in d.rglob("*") if p.is_file() and not skipped(p)]
            unbudgeted[name] = {
                "files": len(files),
                "bytes": sum(p.stat().st_size for p in files),
            }
    return found, unbudgeted


def check_claims(errors):
    checks = []

    def add(where, label, expected, actual):
        ok = str(expected) == str(actual)
        checks.append({"where": where, "claim": label, "expected": expected, "actual": actual, "ok": ok})
        if not ok:
            errors.append(f"数字承诺不一致 [{where}] {label}: 数据={expected} 文本={actual}")

    prompts_path = ROOT / "prompt_lab" / "prompts.json"
    if prompts_path.exists():
        data = json.loads(prompts_path.read_text(encoding="utf-8"))
        stats = data.get("stats", {})
        total = stats.get("total", len(data.get("entries", [])))
        entries = data.get("entries", [])
        if total != len(entries):
            errors.append(f"prompts.json stats.total={total} 与 entries 数 {len(entries)} 不一致")
        if len(entries) != len({e.get('id') for e in entries}):
            errors.append("prompts.json 存在重复 id")

        def scan(path_str, pattern, label, flags=0):
            p = ROOT / path_str
            if not p.exists():
                return
            text = p.read_text(encoding="utf-8")
            matches = re.findall(pattern, text, flags)
            if not matches:
                checks.append({"where": path_str, "claim": label, "expected": total, "actual": None, "ok": False})
                errors.append(f"找不到数字承诺 [{path_str}] {label}（模板改了或文案丢了）")
                return
            for m in matches:
                val = m[0] if isinstance(m, tuple) else m
                add(path_str, label, total, val)

        scan("README.md", r"(\d+) 条提示词", "README 提示词条数")
        scan("README.md", r"- (\d+) 条：参考项目", "README 来源分布条目数")
        scan("prompt_lab/README.md", r"机器可读提示词库：(\d+) 条", "prompt_lab 说明条数")
        scan("prompt_lab/README.md", r"条目：(\d+) 条", "prompt_lab 结果条数")
        scan("prompt_lab/README.md", r"(\d+) 条中优化版最低", "prompt_lab 最低分条数")
        scan("prompt_lab/README.md", r"12 用例 × (\d+) 条目", "prompt_lab 黑盒引用条目数")
        scan("prompt_lab/library.md", r"条目：(\d+) 条（", "library.md 条目数")
        scan("index.html", r"<p[^>]*>(\d+) 条提示词来自", "首页内嵌提示词段条数")
        scan("index.html", r"合计 <b>(\d+)</b> 条", "首页内嵌来源分布合计")

        lib_path = ROOT / "prompt_lab" / "library.md"
        if lib_path.exists():
            lib_text = lib_path.read_text(encoding="utf-8")
            lib_entries = re.findall(r"^### (\S+) · ", lib_text, re.M)
            add("prompt_lab/library.md", "library.md 标题条目数", total, len(lib_entries))
            missing = sorted({e["id"] for e in entries} - set(lib_entries))
            if missing:
                errors.append(f"library.md 缺少条目: {missing}")
            en_blocks = len(re.findall(r"^\*\*English\*\*$", lib_text, re.M))
            add("prompt_lab/library.md", "library.md 英文版条数", total, en_blocks)
            if "{{" in lib_text:
                errors.append("library.md 仍含 {{var}} 占位符")
        missing_en = sorted(e.get("id", "?") for e in entries if not str(e.get("optimized_text_en", "")).strip())
        if missing_en:
            errors.append(f"prompts.json 缺少英文版: {missing_en}")
        tpl_text = "".join((ROOT / "tools" / "index_template" / name).read_text(encoding="utf-8") for name in ("body.html", "app.js", "style.css"))
        if "学习进度" in tpl_text:
            errors.append("首页模板仍含学习进度")
        if "{{" in tpl_text:
            errors.append("首页模板仍含 {{var}} 占位符写法")
        if "column-count" in tpl_text:
            errors.append("首页模板仍含瀑布列布局 column-count")

    roadmap_path = ROOT / "data" / "roadmap.json"
    if roadmap_path.exists():
        road = json.loads(roadmap_path.read_text(encoding="utf-8"))
        n_nodes, n_rel = len(road.get("nodes", [])), len(road.get("relations", []))
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for m in re.finditer(r"(\d+) 个概念节点与 (\d+) 条关系", readme):
            add("README.md", "概念节点数", n_nodes, m.group(1))
            add("README.md", "关系数", n_rel, m.group(2))
        for m in re.finditer(r"(\d+) 个概念节点、六类关系 (\d+) 条", readme):
            add("README.md", "概念节点数（文件表）", n_nodes, m.group(1))
            add("README.md", "关系数（文件表）", n_rel, m.group(2))

    stations = [d for d in (ROOT / "stations").iterdir() if d.is_dir()] if (ROOT / "stations").exists() else []
    readme_path = ROOT / "README.md"
    if readme_path.exists():
        readme_text = readme_path.read_text(encoding="utf-8")
        for m in re.finditer(r"(\d+) 个站点", readme_text):
            add("README.md", "站点数", len(stations), m.group(1))
        repro_path = ROOT / "evidence" / "repro_runs.json"
        if repro_path.exists():
            repro = json.loads(repro_path.read_text(encoding="utf-8"))
            runs = repro.get("stations", {})
            passed = sum(1 for v in runs.values() if isinstance(v, dict) and v.get("status") == "pass")
            for m in re.finditer(r"(\d+)/(\d+) 个复现脚本", readme_text):
                add("README.md", "README 复现脚本通过数", f"{passed}/{len(runs)}", f"{m.group(1)}/{m.group(2)}")
        glossary_path = ROOT / "data" / "concept_glossary.json"
        if glossary_path.exists():
            glossary = json.loads(glossary_path.read_text(encoding="utf-8"))
            entries = glossary.get("entries", [])
            for m in re.finditer(r"(\d+) 条术语词典", readme_text):
                add("README.md", "术语词典条数", len(entries), m.group(1))
        try:
            import build_index
            _html, embedded_n, _groups, _prompts = build_index.build_html()
            for m in re.finditer(r"内嵌 (\d+) 篇", readme_text):
                add("README.md", "内嵌文档篇数", embedded_n, m.group(1))
        except Exception as exc:
            errors.append(f"README embedded docs count check failed: {exc}")

    return checks


def check_budget_raises(errors):
    for label, entries in BUDGET_RAISES.items():
        if label not in BUDGETS:
            errors.append(f"BUDGET_RAISES 指向未知预算键: {label}")
            continue
        if not entries:
            continue
        prev = None
        for i, e in enumerate(entries):
            tag = f"BUDGET_RAISES[{label}][{i}]"
            if not isinstance(e.get("to"), int):
                errors.append(f"{tag} 缺少整数 to")
            if prev is not None and "from" in e and e["from"] != prev:
                errors.append(f"{tag} from={e['from']} 与上一条 to={prev} 不衔接")
            if e.get("legacy"):
                if not str(e.get("note", "")).strip():
                    errors.append(f"{tag} legacy 记录必须写 note 说明历史来源")
            else:
                for key, why in (
                    ("compressed", "已先压缩/移出什么"),
                    ("user_consent", "用户同意原话与日期"),
                    ("changelog", "CHANGELOG 条目与为何不能压缩"),
                ):
                    if not str(e.get(key, "")).strip():
                        errors.append(f"{tag} 上调预算缺三要素之一 {key}（{why}）")
                consent = str(e.get("user_consent", ""))
                if consent and not any(w in consent for w in BUDGET_CONSENT_WORDS):
                    errors.append(f"{tag} user_consent 未包含用户同意字样: {consent!r}")
            prev = e.get("to")
        last = entries[-1]
        if BUDGETS.get(label) != last.get("to"):
            errors.append(
                f"预算值与登记不一致 [{label}]: BUDGETS={BUDGETS.get(label)} B，BUDGET_RAISES 末条 to={last.get('to')} B；"
                "修复: 上调预算须先在 BUDGET_RAISES 追加记录，写清 compressed / user_consent / changelog 三要素"
            )


def check_paths(errors, warnings):
    checked = 0
    targets = []
    for name in ("README.md", "docs/README.md", "prompt_lab/README.md"):
        p = ROOT / name
        if p.exists():
            targets.append(p)
    targets += [p for p in markdown_files() if rel(p).startswith("research/")]
    token_re = re.compile(r"`([^`\n]+)`")
    for p in targets:
        text = p.read_text(encoding="utf-8")
        for token in token_re.findall(text):
            t = token.strip()
            if not t.startswith(PATH_PREFIXES):
                continue
            if any(ch in t for ch in ("*", "{", "}", "…", "<", ">", " ", "|")):
                continue
            if not re.search(r"\.(md|py|json|ps1|txt|ya?ml)$", t):
                continue
            if t == "evidence/agent_surface_report.json":
                continue
            checked += 1
            if not (ROOT / t).exists():
                errors.append(f"路径引用不存在 [{rel(p)}] `{t}`")
    return checked


def check_unregistered_md(errors):
    sys.path.insert(0, str(ROOT / "tools"))
    try:
        import build_index
    except SystemExit as exc:
        errors.append(f"build_index.py 导入即退出: {exc}")
        return 0
    embedded = set(build_index.embedded_doc_rels())
    listed_md = {r for r in embedded if r.lower().endswith(".md")}
    other = sorted(r for r in embedded if not r.lower().endswith(".md") and not r.lower().endswith(".jsonl"))
    on_disk = {rel(p) for p in markdown_files() if not rel(p).startswith(".github/")}
    extra = sorted(r for r in (on_disk - listed_md) if not build_index.is_non_embedded(r))
    missing = sorted(r for r in embedded if not (ROOT / r).exists())
    if other:
        errors.append(f"内嵌文档清单只允许 Markdown 与可嵌入的 JSONL: {other}")
    if extra:
        errors.append(f"修复: 在 tools/build_index.py 的 DOC_GROUPS 登记内嵌，或加入非内嵌归档清单 | 既未内嵌也未登记为非内嵌归档的 Markdown: {extra}")
    if missing:
        errors.append(f"内嵌清单指向不存在的文件: {missing}")
    return len(embedded)


def check_agent_evals(errors):
    path = ROOT / "agent" / "evals" / "basic-checks.jsonl"
    if not path.exists():
        errors.append("缺少 agent/evals/basic-checks.jsonl")
        return 0
    rows = 0
    seen = set()
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"basic-checks.jsonl 第 {line_no} 行不是合法 JSON: {exc}")
            continue
        rows += 1
        item_id = item.get("id")
        for key in ("id", "capability", "input", "expect", "check"):
            if not item.get(key):
                errors.append(f"basic-checks.jsonl 第 {line_no} 行缺少 {key}")
        if item_id in seen:
            errors.append(f"basic-checks.jsonl id 重复: {item_id}")
        seen.add(item_id)
        if item.get("capability") not in AGENT_EVAL_CAPS:
            errors.append(f"basic-checks.jsonl {item_id} capability 越界: {item.get('capability')}")
        if item.get("check") not in AGENT_EVAL_CHECKS:
            errors.append(f"basic-checks.jsonl {item_id} check 越界: {item.get('check')}")
        expect = item.get("expect")
        if not isinstance(expect, dict) or expect.get("status") not in {"ok", "needs_input", "blocked", "error"}:
            errors.append(f"basic-checks.jsonl {item_id} expect.status 非法")
        elif item.get("check") == "json_keys" and not expect.get("json_keys"):
            errors.append(f"basic-checks.jsonl {item_id} json_keys 检查缺少 json_keys")
    if rows < 8:
        errors.append(f"basic-checks.jsonl 至少 8 条，当前 {rows}")
    return rows


def check_workbench(errors):
    wb = ROOT / "workbench.html"
    studio = ROOT / "studio"
    data_files = sorted(studio.glob("data_*.py"))
    py_files = sorted(studio.glob("*.py"))
    html_bytes = 0
    if not wb.exists():
        errors.append("缺少 workbench.html：运行 python -X utf8 studio/build_workbench.py 重建")
    else:
        text = wb.read_text(encoding="utf-8", errors="ignore")
        html_bytes = len(text.encode("utf-8"))
        if "<!DOCTYPE html>" not in text or "__ARCHS__" in text or html_bytes < 100000:
            errors.append("workbench.html 结构不完整、过小或含未替换占位符")
    if len(data_files) != 21:
        errors.append(f"studio/data_*.py 应为 21 个工作站数据源，实际 {len(data_files)}")
    archs_reg = studio / "archs.json"
    reg_count = 0
    if not archs_reg.exists():
        errors.append("缺少 studio/archs.json 单一注册表（ADR-002）")
    else:
        try:
            reg_items = json.loads(archs_reg.read_text(encoding="utf-8"))
            reg_count = len(reg_items)
            if reg_count != len(data_files):
                errors.append(f"studio/archs.json 条目数 ({reg_count}) 与 data_*.py ({len(data_files)}) 不一致")
        except Exception as exc:  # noqa: BLE001
            errors.append(f"studio/archs.json 解析失败: {exc}")
    for p in py_files:
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(f"studio 源文件异常：{p.relative_to(ROOT).as_posix()}")
    return {"html_bytes": html_bytes, "studio_py_files": len(py_files), "station_data_files": len(data_files), "registry_entries": reg_count}


def check_evidence_contract(errors):
    n = 0
    for p in sorted((ROOT / "research").rglob("evidence.json")) if (ROOT / "research").exists() else []:
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{rel(p)} 不是合法 JSON: {exc}")
            continue
        items = data.get("items")
        if not isinstance(items, list) or not items:
            errors.append(f"{rel(p)} 缺少 items 数组")
            continue
        ids = set()
        for i, item in enumerate(items):
            n += 1
            for key in ("id", "claim", "confidence", "authority", "source", "status"):
                if not item.get(key):
                    errors.append(f"{rel(p)} items[{i}] 缺少 {key}")
            if item.get("confidence") not in CONFIDENCE:
                errors.append(f"{rel(p)} {item.get('id')} confidence 越界: {item.get('confidence')}")
            if item.get("authority") not in AUTHORITY:
                errors.append(f"{rel(p)} {item.get('id')} authority 越界: {item.get('authority')}")
            if item.get("id") in ids:
                errors.append(f"{rel(p)} 证据 id 重复: {item.get('id')}")
            ids.add(item.get("id"))
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="有错误时退出码 1")
    ap.add_argument("--report", action="store_true", help="写 evidence/agent_surface_report.json")
    args = ap.parse_args()

    errors, warnings = [], []
    rows, by_cat, bytes_by_cat = collect_inventory()
    agent_rules, unbudgeted = collect_agent_surfaces()

    # 预算
    budget_rows = []

    def note_ratio(label, actual, limit):
        ratio = actual / limit if limit else 0.0
        if ratio >= BUDGET_WARN_RATIO:
            warnings.append(
                f"预算余量告警：{label} 已用 {actual}/{limit} B（{ratio:.1%}，余 {limit - actual} B；阈值 ≥{int(BUDGET_WARN_RATIO * 100)}%，上调须按预算政策留三要素）"
            )
        return round(1 - ratio, 4)

    def check_budget(label, actual, limit):
        ok = actual <= limit
        budget_rows.append({"label": label, "bytes": actual, "limit": limit, "ok": ok, "headroom_ratio": note_ratio(label, actual, limit)})
        if not ok:
            errors.append(f"修复: 精简该文件或将细节移入 research 非内嵌归档；预算超限 {label}: {actual} B > {limit} B；确需上调须在 BUDGET_RAISES 登记 compressed / user_consent / changelog 三要素")

    check_budget("常驻 Agent 规则文件合计", sum(agent_rules.values()), BUDGETS["常驻 Agent 规则文件合计"])
    for path, size in agent_rules.items():
        if path.endswith("SKILL.md"):
            limit = BUDGETS["单份 SKILL.md"]
            budget_rows.append({"label": f"SKILL {path}", "bytes": size, "limit": limit, "ok": size <= limit})
            if size > limit:
                errors.append(f"预算超限 SKILL.md [{path}]: {size} B > {limit} B")
    for name, limit in BUDGETS.items():
        if name in ("常驻 Agent 规则文件合计", "单份 SKILL.md", "内嵌 Markdown 合计", "research 单篇文档"):
            continue
        p = ROOT / name
        if p.exists():
            check_budget(name, p.stat().st_size, limit)
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    import build_index as _bi
    total_used = sum(r["bytes"] for r in rows)
    embedded_used = sum(r["bytes"] for r in rows if not _bi.is_non_embedded(r["path"]))
    non_embedded_used = total_used - embedded_used
    check_budget("内嵌 Markdown 合计", embedded_used, BUDGETS["内嵌 Markdown 合计"])
    research_limit = BUDGETS["research 单篇文档"]
    for r in rows:
        if r["category"] == "调研":
            budget_rows.append({
                "label": f"research {r['path']}", "bytes": r["bytes"],
                "limit": research_limit, "ok": r["bytes"] <= research_limit,
                "headroom_ratio": note_ratio(f"research {r['path']}", r["bytes"], research_limit),
            })
            if r["bytes"] > research_limit:
                errors.append(f"预算超限 research 单篇 [{r['path']}]: {r['bytes']} B")

    if unbudgeted:
        warnings.append(f"发现未纳入预算的 Agent 面目录: {unbudgeted}")

    check_budget_raises(errors)
    embedded_limit = BUDGETS["内嵌 Markdown 合计"]
    headroom_ratio = round((embedded_limit - embedded_used) / embedded_limit, 4)

    checks = check_claims(errors)
    path_refs = check_paths(errors, warnings)
    registered = check_unregistered_md(errors)
    evidence_items = check_evidence_contract(errors)
    eval_cases = check_agent_evals(errors)
    workbench_info = check_workbench(errors)

    report = {
        "schema": "agent_surface_report/v1",
        "run_on": _dt.date.today().isoformat(),
        "summary": {
            "markdown_files": len(rows),
            "markdown_bytes": total_used,
            "embedded_markdown_bytes": embedded_used,
            "non_embedded_markdown_bytes": non_embedded_used,
            "headroom_ratio": headroom_ratio,
            "budget_used_ratio": round(embedded_used / embedded_limit, 4),
            "by_category": {
                k: {"files": by_cat[k], "bytes": bytes_by_cat[k]} for k in sorted(by_cat, key=lambda x: -bytes_by_cat[x])
            },
            "agent_rules": agent_rules,
            "unbudgeted_agent_dirs": unbudgeted,
            "registered_docs": registered,
            "path_refs_checked": path_refs,
            "evidence_items": evidence_items,
            "agent_eval_cases": eval_cases,
            "workbench": workbench_info,
            "claim_checks": checks,
            "budgets": budget_rows,
        },
        "files": rows,
        "errors": errors,
        "warnings": warnings,
    }
    if args.report:
        out = ROOT / "evidence" / "agent_surface_report.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    else:
        print(json.dumps({
            "ok": not errors,
            "markdown_files": len(rows),
            "markdown_bytes": report["summary"]["markdown_bytes"],
            "embedded_markdown_bytes": embedded_used,
            "non_embedded_markdown_bytes": non_embedded_used,
            "headroom_ratio": headroom_ratio,
            "budget_used_ratio": round(embedded_used / embedded_limit, 4),
            "agent_rule_bytes": sum(agent_rules.values()),
            "claim_checks": len(checks),
            "claim_failures": sum(1 for c in checks if not c["ok"]),
            "path_refs_checked": path_refs,
            "evidence_items": evidence_items,
            "agent_eval_cases": eval_cases,
            "workbench": workbench_info,
            "errors": errors,
            "warnings": warnings,
        }, ensure_ascii=False, indent=2))
    if args.check and errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()