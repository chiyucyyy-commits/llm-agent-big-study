#!/usr/bin/env python3
"""面向 Agent 的指令面审计与数字承诺对账。

- 清单：所有面向 Agent / 读者的文本文件与字节数，按类别汇总并核对预算。
- 对账：README、prompt_lab、首页模板与 index.html 里的数字承诺必须等于实际数据。
- 引用：文档里点名的仓库内路径必须存在；未登记的 Markdown 直接报错。
- 合同：research/**/evidence.json 的每条证据必须有 id/claim/confidence/authority/source/status。
- 准入：常驻 Agent 规则文件（AGENTS.md、CLAUDE.md）合计 ≤ 2,048 B；每份 SKILL.md ≤ 32 KB。

用法：
  python -X utf8 tools/audit_agent_surface.py --check
  python -X utf8 tools/audit_agent_surface.py --report
"""
import argparse
import datetime as _dt
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORE_PARTS = {".git", ".venv", ".ctx", "__pycache__", "node_modules"}

ROOT_NAV = [
    "README.md", "capabilities.md", "roadmap.md", "external_landscape.md",
    "sources.md", "misconceptions.md", "known_uncertainties.md", "coverage-gap.md",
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
    "常驻 Agent 规则文件合计": ("agent_rules", 2048),
    "单份 SKILL.md": ("skill", 32768),
    "README.md": ("file:README.md", 16384),
    "sources.md": ("file:sources.md", 40960),
    "external_landscape.md": ("file:external_landscape.md", 40960),
    "known_uncertainties.md": ("file:known_uncertainties.md", 65536),
    "research 单篇文档": ("research_each", 65536),
    "全部 Markdown 合计": ("md_total", 1200000),
}
PATH_PREFIXES = ("tools/", "prompt_lab/", "stations/", "eval/", "data/", "evidence/", "research/")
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
        return "根导航文档"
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
        scan("tools/build_index.py", r"<p[^>]*>(\d+) 条提示词来自", "首页模板提示词段条数")
        scan("tools/build_index.py", r"合计 <b>(\d+)</b> 条", "首页模板来源分布合计")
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
        for m in re.finditer(r"(\d+) 个站点", readme_path.read_text(encoding="utf-8")):
            add("README.md", "站点数", len(stations), m.group(1))

    return checks


def check_paths(errors, warnings):
    checked = 0
    targets = []
    for name in ("README.md", "prompt_lab/README.md"):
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
            if not re.search(r"\.(md|py|json|ps1|txt)$", t):
                continue
            if t == "evidence/agent_surface_report.json":
                continue
            checked += 1
            if not (ROOT / t).exists():
                errors.append(f"路径引用不存在 [{rel(p)}] `{t}`")
    return checked


def check_unregistered_md(errors):
    bi = ROOT / "tools" / "build_index.py"
    if not bi.exists():
        return 0
    import contextlib
    import io
    from pathlib import Path

    index_html = (ROOT / "index.html").resolve()
    orig_write_text = Path.write_text

    def _skip_index_write(self, data, *args, **kwargs):
        if self.resolve() == index_html:
            return len(data)
        return orig_write_text(self, data, *args, **kwargs)

    spec = importlib.util.spec_from_file_location("_build_index_for_audit", bi)
    mod = importlib.util.module_from_spec(spec)
    Path.write_text = _skip_index_write
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            spec.loader.exec_module(mod)
    except SystemExit as exc:
        errors.append(f"build_index.py 导入即退出: {exc}")
        return 0
    finally:
        Path.write_text = orig_write_text
    listed = {r for g in mod.DOC_GROUPS for r, _ in g["items"]}
    on_disk = {rel(p) for p in markdown_files()}
    extra = sorted(on_disk - listed)
    missing = sorted(listed - on_disk)
    if extra:
        errors.append(f"未登记到 DOC_GROUPS 的 Markdown: {extra}")
    if missing:
        errors.append(f"DOC_GROUPS 指向不存在的 Markdown: {missing}")
    return len(listed)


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

    def check_budget(label, actual, limit):
        ok = actual <= limit
        budget_rows.append({"label": label, "bytes": actual, "limit": limit, "ok": ok})
        if not ok:
            errors.append(f"预算超限 {label}: {actual} B > {limit} B")

    check_budget("常驻 Agent 规则文件合计", sum(agent_rules.values()), BUDGETS["常驻 Agent 规则文件合计"][1])
    for path, size in agent_rules.items():
        if path.endswith("SKILL.md"):
            budget_rows.append({
                "label": f"SKILL {path}", "bytes": size,
                "limit": BUDGETS["单份 SKILL.md"][1], "ok": size <= BUDGETS["单份 SKILL.md"][1],
            })
            if size > BUDGETS["单份 SKILL.md"][1]:
                errors.append(f"预算超限 SKILL.md [{path}]: {size} B > {BUDGETS['单份 SKILL.md'][1]} B")
    for name, (_, limit) in BUDGETS.items():
        if name in ("常驻 Agent 规则文件合计", "单份 SKILL.md", "全部 Markdown 合计", "research 单篇文档"):
            continue
        p = ROOT / ("README.md" if name == "README.md" else name)
        if p.exists():
            check_budget(name, p.stat().st_size, limit)
    check_budget("全部 Markdown 合计", sum(r["bytes"] for r in rows), BUDGETS["全部 Markdown 合计"][1])
    for r in rows:
        if r["category"] == "调研":
            budget_rows.append({
                "label": f"research {r['path']}", "bytes": r["bytes"],
                "limit": BUDGETS["research 单篇文档"][1], "ok": r["bytes"] <= BUDGETS["research 单篇文档"][1],
            })
            if r["bytes"] > BUDGETS["research 单篇文档"][1]:
                errors.append(f"预算超限 research 单篇 [{r['path']}]: {r['bytes']} B")

    if unbudgeted:
        warnings.append(f"发现未纳入预算的 Agent 面目录: {unbudgeted}")

    checks = check_claims(errors)
    path_refs = check_paths(errors, warnings)
    registered = check_unregistered_md(errors)
    evidence_items = check_evidence_contract(errors)

    report = {
        "schema": "agent_surface_report/v1",
        "run_on": _dt.date.today().isoformat(),
        "summary": {
            "markdown_files": len(rows),
            "markdown_bytes": sum(r["bytes"] for r in rows),
            "by_category": {
                k: {"files": by_cat[k], "bytes": bytes_by_cat[k]} for k in sorted(by_cat, key=lambda x: -bytes_by_cat[x])
            },
            "agent_rules": agent_rules,
            "unbudgeted_agent_dirs": unbudgeted,
            "registered_docs": registered,
            "path_refs_checked": path_refs,
            "evidence_items": evidence_items,
            "claim_checks": checks,
            "budgets": budget_rows,
        },
        "files": rows,
        "errors": errors,
        "warnings": warnings,
    }
    out = ROOT / "evidence" / "agent_surface_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if args.report:
        print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    else:
        print(json.dumps({
            "ok": not errors,
            "markdown_files": len(rows),
            "markdown_bytes": report["summary"]["markdown_bytes"],
            "agent_rule_bytes": sum(agent_rules.values()),
            "claim_checks": len(checks),
            "claim_failures": sum(1 for c in checks if not c["ok"]),
            "path_refs_checked": path_refs,
            "evidence_items": evidence_items,
            "errors": errors,
            "warnings": warnings,
        }, ensure_ascii=False, indent=2))
    if args.check and errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()