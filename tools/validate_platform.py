import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_index import STATIONS as STATION_DEFS
REPO = Path(os.environ["REFERENCE_REPO"]) if os.environ.get("REFERENCE_REPO") else None
ALLOWED_REL = {"depends_on", "verifies", "produces", "governs", "repairs", "maps_to"}
NODE_FIELDS = {"id", "title", "domain", "purpose", "trigger", "inputs", "outputs", "evidence", "status", "source"}
STATIONS = [s["id"] for s in STATION_DEFS]
REQUIRED = ["README.md", "index.html", "docs/capabilities.md", "docs/roadmap.md", "docs/sources.md", "docs/misconceptions.md", "docs/known_uncertainties.md", "docs/coverage-gap.md", "CHANGELOG.md", "eval/criteria.md", "eval/rubric_blind.md", "eval/rubric_capstone.md", "eval/pre_test.json", "eval/post_test.json", "eval/answer_key.json", "eval/personal_paths.md", "evidence/personal_runs/track_a_blackbox_ab.json", "evidence/personal_runs/track_b_agent_team.json", "evidence/personal_runs/track_c_hello_agents.json", "tools/score_test.py", "tools/personal_paths_check.py", "tools/personal_ab_tally.py"]
VOLATILE_START = "<!-- volatile:start"
VOLATILE_END = "<!-- volatile:end -->"


def main():
    errors = []
    warnings = []
    info = {}

    for rel in REQUIRED:
        if not (ROOT / rel).exists():
            errors.append(f"missing required file: {rel}")

    sources_text = (ROOT / "docs" / "sources.md").read_text(encoding="utf-8") if (ROOT / "docs" / "sources.md").exists() else ""
    source_ids = set(re.findall(r"^\|\s*(S\d{2,3})\s*\|", sources_text, re.M))

    roadmap_path = ROOT / "data" / "roadmap.json"
    if roadmap_path.exists():
        data = json.loads(roadmap_path.read_text(encoding="utf-8"))
        nodes = data.get("nodes", [])
        relations = data.get("relations", [])
        ids = [n.get("id") for n in nodes]
        if len(ids) != len(set(ids)):
            errors.append("roadmap duplicate node ids")
        for n in nodes:
            missing = NODE_FIELDS - set(n)
            if missing:
                errors.append(f"roadmap node {n.get('id')} missing fields {sorted(missing)}")
            for ref in re.findall(r"\bS\d{2,3}\b", str(n.get("source", ""))):
                if ref not in source_ids:
                    errors.append(f"roadmap node {n.get('id')} references unknown source {ref}")
        types = Counter()
        linked = set()
        for r in relations:
            if r.get("type") not in ALLOWED_REL:
                errors.append(f"roadmap relation bad type: {r}")
            if r.get("from") not in ids or r.get("to") not in ids:
                errors.append(f"roadmap relation unknown node: {r}")
            types[r.get("type")] += 1
            linked.add(r.get("from"))
            linked.add(r.get("to"))
        for node_id in ids:
            if node_id not in linked:
                errors.append(f"roadmap isolated node: {node_id}")
        missing_types = ALLOWED_REL - set(types)
        if missing_types:
            errors.append(f"roadmap missing relation types: {sorted(missing_types)}")
        info["roadmap"] = {"nodes": len(nodes), "relations": len(relations), "types": dict(types)}

    known_quiz_ids = set()
    for st in STATIONS:
        d = ROOT / "stations" / st
        for name in ["讲义.md", "anchor.md", "failure.md", "quiz.md"]:
            if not (d / name).exists():
                errors.append(f"station {st} missing {name}")
        repro = d / "repro"
        if not repro.exists():
            errors.append(f"station {st} missing repro/")
        else:
            if not list(repro.glob("*.py")):
                errors.append(f"station {st} repro has no .py")
            if not (repro / "expected.txt").exists():
                errors.append(f"station {st} repro missing expected.txt")
        quiz_path = d / "quiz.md"
        if quiz_path.exists():
            qtext = quiz_path.read_text(encoding="utf-8")
            qids = re.findall(rf"S{int(st[:2])}-Q\d+", qtext)
            uniq = sorted(set(qids), key=lambda x: int(x.split("-Q")[1]))
            if len(uniq) < 3 or len(uniq) > 5:
                errors.append(f"station {st} quiz count {len(uniq)} not in 3..5")
            if "先预测再运行" not in qtext:
                errors.append(f"station {st} quiz missing 先预测再运行")
            known_quiz_ids.update(uniq)
    info["quiz_ids"] = sorted(known_quiz_ids, key=lambda x: (int(x.split("-")[0][1:]), int(x.split("-Q")[1])))

    mis_text = (ROOT / "docs" / "misconceptions.md").read_text(encoding="utf-8") if (ROOT / "docs" / "misconceptions.md").exists() else ""
    for ref in re.findall(r"\b(?:S\d-Q\d+|PRE-\d{2}|POST-\d{2})\b", mis_text):
        if ref.startswith("S") and ref not in known_quiz_ids:
            errors.append(f"misconception references unknown quiz id {ref}")

    for path in ROOT.rglob("*.md"):
        if {".venv", ".git", ".ctx", ".github", ".pytest_cache"} & set(path.parts):
            continue
        text = path.read_text(encoding="utf-8")
        if text.count(VOLATILE_START) != text.count(VOLATILE_END):
            errors.append(f"unbalanced volatile markers in {path.relative_to(ROOT)}")
        for sid in set(re.findall(r"\bS\d{2,3}\b", text)):
            if sid not in source_ids and path.name not in ("sources.md",):
                errors.append(f"修复: 在 docs/sources.md 登记 {sid} 或改用已登记编号 | {path.relative_to(ROOT)} references unknown source {sid}")

    snapshot_path = ROOT / "evidence" / "anchor_snapshot.json"
    if snapshot_path.exists():
        snap = json.loads(snapshot_path.read_text(encoding="utf-8"))
        drift = []
        for rel, entry in snap.get("files", {}).items():
            if not entry.get("exists"):
                errors.append(f"snapshot missing file {rel}")
                continue
            for r in entry.get("ranges", []):
                if not r.get("valid"):
                    errors.append(f"snapshot invalid range {rel}:{r.get('spec')}")
            cur = REPO / rel if REPO else None
            if cur is not None and cur.exists():
                cur_hash = hashlib.sha256(cur.read_bytes()).hexdigest()
                if cur_hash != entry.get("sha256"):
                    drift.append(rel)
        info["anchor_snapshot"] = {"files": len(snap.get("files", {})), "drift": drift, "live_check": bool(REPO)}
        if drift:
            warnings.append(f"参考项目文件在快照后有变动: {drift}")
    else:
        errors.append("missing anchor snapshot")

    for name in ("pre", "post"):
        p = ROOT / "eval" / f"{name}_test.json"
        if not p.exists():
            continue
        t = json.loads(p.read_text(encoding="utf-8"))
        singles = [i for i in t["items"] if i["type"] == "single"]
        scenarios = [i for i in t["items"] if i["type"] == "scenario"]
        if len(singles) != 20:
            errors.append(f"{name}_test needs 20 single items, got {len(singles)}")
        if sum(i["points"] for i in singles) != 40:
            errors.append(f"{name}_test single points != 40")
        if len(scenarios) != 2 or sum(i["points"] for i in scenarios) != 60:
            errors.append(f"{name}_test scenarios must be 2 with 60 points")
        for s in scenarios:
            if sum(c["points"] for c in s["criteria"]) != s["points"]:
                errors.append(f"{name}_test {s['id']} criteria sum mismatch")
    key_path = ROOT / "eval" / "answer_key.json"
    if key_path.exists():
        keys = json.loads(key_path.read_text(encoding="utf-8"))
        for name in ("pre", "post"):
            t = json.loads((ROOT / "eval" / f"{name}_test.json").read_text(encoding="utf-8"))
            answers = keys[name]
            for item in t["items"]:
                if item["type"] == "single" and item["id"] not in answers:
                    errors.append(f"answer key missing {item['id']}")
            dist = Counter(v["answer"] for v in answers.values())
            if max(dist.values()) > 10:
                warnings.append(f"{name} answer distribution skewed: {dict(dist)}")
            info[f"{name}_answer_dist"] = dict(dist)

    evidence_path = ROOT / "evidence" / "repro_runs.json"
    if evidence_path.exists():
        runs = json.loads(evidence_path.read_text(encoding="utf-8"))
        info["repro_runs"] = {k: v.get("status") for k, v in runs.get("stations", {}).items()} if isinstance(runs.get("stations"), dict) else runs.get("status")
    else:
        warnings.append("repro_runs.json not generated yet")

    if (ROOT / "index.html").exists():
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for st in STATIONS:
            if st not in html:
                errors.append(f"index.html missing station {st}")
        style = re.search(r"<style>([\s\S]*?)</style>", html)
        if style and "border-left" in style.group(1):
            warnings.append("index.html contains left-border accent; check design preference")
        if "__DOCS__" in html or "__DOC_LIB__" in html:
            errors.append("index.html still has unembedded doc placeholder; rebuild with tools/build_index.py")
        lib_m = re.search(r"const DOC_LIB = (\[.*?\]);\n", html, re.S)
        st_m = re.search(r"const STATION_LIB = (\[.*?\]);\n", html, re.S)
        doc_lib = json.loads(lib_m.group(1)) if lib_m else []
        station_lib = json.loads(st_m.group(1)) if st_m else []
        md_docs = sorted({it["p"] for g in doc_lib for it in g["items"]} | {d["p"] for sg in station_lib for st in sg["stations"] for d in st["docs"]})
        missing_docs = [rel for rel in md_docs if rel not in html]
        if missing_docs:
            errors.append(f"index.html missing embedded docs (rebuild tools/build_index.py): {missing_docs}")
        info["index_html_chars"] = len(html)
        info["embedded_docs"] = len(md_docs)
        if "池鱼cy" not in html:
            errors.append("index.html missing author signature")
        if "让AI更会用AI" not in html:
            errors.append("index.html missing tagline")
        if "https://github.com/chiyucyyy-commits/llm-agent-big-study" not in html:
            errors.append("index.html missing GitHub repository link")
        try:
            from build_index import build_html
            fresh_html, *_ = build_html()
            if fresh_html != html:
                errors.append("修复: 运行 python -X utf8 tools/build_index.py 重建 index.html | index.html is stale or differs from build_index.build_html()")
        except Exception as exc:
            errors.append(f"index.html freshness check failed: {exc}")

    wb_path = ROOT / "workbench.html"
    wb_script = ROOT / "studio" / "build_workbench.py"
    if not wb_path.exists():
        errors.append("missing workbench.html (run python -X utf8 studio/build_workbench.py)")
    if not wb_script.exists():
        errors.append("missing studio/build_workbench.py")
    if wb_path.exists() and wb_script.exists():
        wb_html = wb_path.read_text(encoding="utf-8")
        info["workbench_html_chars"] = len(wb_html)
        studio_data = sorted((ROOT / "studio").glob("data_*.py"))
        info["workbench_station_sources"] = len(studio_data)
        if len(studio_data) != 21:
            errors.append(f"studio/data_*.py station source count {len(studio_data)} != 21")
        if "__ARCHS__" in wb_html or "<!DOCTYPE html>" not in wb_html or len(wb_html) < 100000:
            errors.append("workbench.html looks truncated or corrupt (rebuild studio/build_workbench.py)")
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("llmabs_build_workbench", wb_script)
            wb_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(wb_mod)
            fresh_wb = wb_mod.build_workbench_html()
            if fresh_wb != wb_html:
                errors.append("修复: 运行 python -X utf8 studio/build_workbench.py 重建 workbench.html | workbench.html is stale or differs from studio/build_workbench.build_workbench_html()")
        except Exception as exc:
            errors.append(f"workbench.html freshness check failed: {exc}")
        manifest_path = ROOT / "evidence" / "build_manifest.json"
        if not manifest_path.exists():
            errors.append("missing evidence/build_manifest.json (run python -X utf8 tools/build_all.py)")
        else:
            try:
                manifest_inputs = json.loads(manifest_path.read_text(encoding="utf-8")).get("inputs", {})
                for src in sorted((ROOT / "studio").glob("*.py")):
                    rel_src = src.relative_to(ROOT).as_posix()
                    item = manifest_inputs.get(rel_src)
                    actual_sha = hashlib.sha256(src.read_bytes()).hexdigest()
                    if not item or item != actual_sha:
                        errors.append(f"studio/ 源文件与构建清单不一致（改后未重建）: {rel_src}；运行 python -X utf8 tools/build_all.py")
            except Exception as exc:
                errors.append(f"studio/ 构建清单核对失败: {exc}")

    for community_rel in ["LICENSE", "LICENSE-CONTENT", "CITATION.cff", ".github/CODE_OF_CONDUCT.md", ".github/CONTRIBUTING.md", ".github/SECURITY.md"]:
        if not (ROOT / community_rel).exists():
            errors.append(f"missing open-source community file: {community_rel}")

    public_patterns = {
        "项目专名": "Job" + r"Compass|job" + "compass|\u804c\u822a|Spark" + "Trail|spark" + "trail",
        "本地绝对路径": r"[A-Za-z]:[\\/]+(?:Users|项目代码|Python)(?:[\\/]|$)",
        "个人语料标识": r"微信文件传输助手|豆包会话|notes_extract|wxid_[A-Za-z0-9_-]+|会话\s*\d{12,}|xwechat_files",
        "写作时间戳": r"核对日期：20\d\d|写定日期：20\d\d|生成日期：20\d\d|\"generated_at\"|\"captured_at\"|\"reviewed_at\"",
    }
    lint_hits = []
    for path in ROOT.rglob("*"):
        if any(part in {".git", ".venv", ".ctx", "__pycache__", "node_modules", ".pytest_cache"} for part in path.parts):
            continue
        if path.suffix.lower() not in {".md", ".py", ".ps1", ".json", ".jsonl", ".txt", ".yml", ".yaml"}:
            continue
        if path.resolve() == Path(__file__).resolve() or path.name in {"repo_hygiene_check.py", "index.html", "github_repos_snapshot.json", "prompt_library_eval.json"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in public_patterns.items():
            m = re.search(pattern, text)
            if m:
                lint_hits.append(f"{path.relative_to(ROOT).as_posix()}: {label} ({m.group(0)[:40]})")
    info["public_lint_hits"] = lint_hits
    if lint_hits:
        errors.extend(f"public release lint: {hit}" for hit in lint_hits)

    def run_tool(script, info_key, label):
        res = subprocess.run(
            [sys.executable, "-X", "utf8", str(ROOT / "tools" / script), "--check"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        info[info_key] = res.returncode
        if res.returncode != 0:
            tail = (res.stdout or res.stderr or "").strip().splitlines()[-12:]
            errors.append(f"{label} failed: " + " | ".join(tail))

    run_tool("audit_agent_surface.py", "agent_surface_audit_exit", "agent surface audit")
    run_tool("concept_lexicon_check.py", "concept_lexicon_check_exit", "concept lexicon check")
    run_tool("concept_expansion_check.py", "concept_expansion_check_exit", "concept expansion check")
    run_tool("intake_check.py", "intake_check_exit", "intake check")
    run_tool("personal_paths_check.py", "personal_paths_check_exit", "personal paths check")
    run_tool("public_paths_check.py", "public_paths_check_exit", "public paths check")
    run_tool("repo_hygiene_check.py", "repo_hygiene_check_exit", "repo hygiene check")

    audit_script = ROOT / "docs" / "audits" / "ingestion_pipeline_20270101" / "run_audit.py"
    audit_res = subprocess.run(
        [sys.executable, "-X", "utf8", str(audit_script), "--check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    info["ingestion_audit_check_exit"] = audit_res.returncode
    if audit_res.returncode != 0:
        tail = (audit_res.stdout or audit_res.stderr or "").strip().splitlines()[-12:]
        errors.append("ingestion audit check failed: " + " | ".join(tail))

    redline_script = ROOT / "agent" / "evals" / "redline_gate.py"
    redline_res = subprocess.run(
        [sys.executable, "-X", "utf8", str(redline_script), "--check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    info["redline_gate_exit"] = redline_res.returncode
    if redline_res.returncode != 0:
        tail = (redline_res.stdout or redline_res.stderr or "").strip().splitlines()[-12:]
        errors.append("redline gate failed: " + " | ".join(tail))

    result = {"ok": not errors, "errors": errors, "warnings": warnings, "info": info}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if not errors else 1)


if __name__ == "__main__":
    main()