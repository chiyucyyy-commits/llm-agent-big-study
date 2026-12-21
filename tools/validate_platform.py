import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = Path(os.environ["REFERENCE_REPO"]) if os.environ.get("REFERENCE_REPO") else None
ALLOWED_REL = {"depends_on", "verifies", "produces", "governs", "repairs", "maps_to"}
NODE_FIELDS = {"id", "title", "domain", "purpose", "trigger", "inputs", "outputs", "evidence", "status", "source"}
STATIONS = [
    "00_baseline", "01_prompt", "02_context_rag", "03_tools_interfaces", "04_loop_harness",
    "05_memory_state", "06_multi_agent_graph", "07_eval_evidence", "08_frameworks_finetune", "09_capstone",
]
REQUIRED = ["README.md", "index.html", "capabilities.md", "roadmap.md", "sources.md", "misconceptions.md", "known_uncertainties.md", "coverage-gap.md", "CHANGELOG.md", "eval/criteria.md", "eval/rubric_blind.md", "eval/rubric_capstone.md", "eval/pre_test.json", "eval/post_test.json", "eval/answer_key.json", "eval/personal_paths.md", "evidence/personal_runs/track_a_blackbox_ab.json", "evidence/personal_runs/track_b_agent_team.json", "evidence/personal_runs/track_c_hello_agents.json", "tools/score_test.py", "tools/personal_paths_check.py", "tools/personal_ab_tally.py"]
VOLATILE_START = "<!-- volatile:start"
VOLATILE_END = "<!-- volatile:end -->"


def main():
    errors = []
    warnings = []
    info = {}

    for rel in REQUIRED:
        if not (ROOT / rel).exists():
            errors.append(f"missing required file: {rel}")

    sources_text = (ROOT / "sources.md").read_text(encoding="utf-8") if (ROOT / "sources.md").exists() else ""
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

    mis_text = (ROOT / "misconceptions.md").read_text(encoding="utf-8") if (ROOT / "misconceptions.md").exists() else ""
    for ref in re.findall(r"\b(?:S\d-Q\d+|PRE-\d{2}|POST-\d{2})\b", mis_text):
        if ref.startswith("S") and ref not in known_quiz_ids:
            errors.append(f"misconception references unknown quiz id {ref}")

    for path in ROOT.rglob("*.md"):
        if ".venv" in path.parts or ".git" in path.parts or ".ctx" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        if text.count(VOLATILE_START) != text.count(VOLATILE_END):
            errors.append(f"unbalanced volatile markers in {path.relative_to(ROOT)}")
        for sid in set(re.findall(r"\bS\d{2,3}\b", text)):
            if sid not in source_ids and path.name not in ("sources.md",):
                errors.append(f"{path.relative_to(ROOT)} references unknown source {sid}")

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
        md_docs = sorted(
            p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.md") if ".venv" not in p.parts and ".ctx" not in p.parts
        )
        missing_docs = [rel for rel in md_docs if rel not in html]
        if missing_docs:
            errors.append(f"index.html missing embedded docs (rebuild tools/build_index.py): {missing_docs}")
        info["index_html_chars"] = len(html)
        info["embedded_docs"] = len(md_docs)
        if "池鱼cy" not in html:
            errors.append("index.html missing author signature")
        if "让AI更会用AI" not in html:
            errors.append("index.html missing tagline")

    public_patterns = {
        "项目专名": r"参考项目|reference-project|参考项目",
        "本地绝对路径": r"[A-Za-z]:\\\\Users|[A-Za-z]:\\\\项目|[A-Za-z]:\\\\Python",
        "个人语料标识": r"微信文件传输助手|豆包会话|notes_extract|conversation_id",
        "写作时间戳": r"核对日期：20\d\d|写定日期：20\d\d|生成日期：20\d\d|\"generated_at\"|\"captured_at\"|\"reviewed_at\"",
    }
    lint_hits = []
    for path in ROOT.rglob("*"):
        if any(part in {".git", ".venv", ".ctx", "__pycache__", "node_modules"} for part in path.parts):
            continue
        if path.suffix.lower() not in {".md", ".py", ".ps1", ".json", ".txt"}:
            continue
        if path.resolve() == Path(__file__).resolve() or path.name in {"index.html", "github_repos_snapshot.json", "prompt_library_eval.json"}:
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for label, pattern in public_patterns.items():
            m = re.search(pattern, text)
            if m:
                lint_hits.append(f"{path.relative_to(ROOT).as_posix()}: {label} ({m.group(0)[:40]})")
    info["public_lint_hits"] = lint_hits
    if lint_hits:
        errors.extend(f"public release lint: {hit}" for hit in lint_hits)

    audit = subprocess.run(
        [sys.executable, "-X", "utf8", str(ROOT / "tools" / "audit_agent_surface.py"), "--check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    info["agent_surface_audit_exit"] = audit.returncode
    if audit.returncode != 0:
        tail = (audit.stdout or audit.stderr or "").strip().splitlines()[-12:]
        errors.append("agent surface audit failed: " + " | ".join(tail))

    intake = subprocess.run(
        [sys.executable, "-X", "utf8", str(ROOT / "tools" / "intake_check.py"), "--check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    info["intake_check_exit"] = intake.returncode
    if intake.returncode != 0:
        tail = (intake.stdout or intake.stderr or "").strip().splitlines()[-12:]
        errors.append("intake check failed: " + " | ".join(tail))

    personal = subprocess.run(
        [sys.executable, "-X", "utf8", str(ROOT / "tools" / "personal_paths_check.py"), "--check"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    info["personal_paths_check_exit"] = personal.returncode
    if personal.returncode != 0:
        tail = (personal.stdout or personal.stderr or "").strip().splitlines()[-12:]
        errors.append("personal paths check failed: " + " | ".join(tail))

    result = {"ok": not errors, "errors": errors, "warnings": warnings, "info": info}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if not errors else 1)


if __name__ == "__main__":
    main()