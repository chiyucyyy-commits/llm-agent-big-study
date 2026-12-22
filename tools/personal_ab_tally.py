import argparse
import hashlib
import importlib
import json
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACK = ROOT / "evidence" / "personal_runs" / "track_a_blackbox_ab.json"
ARTIFACTS = ROOT / "evidence" / "personal_runs" / "artifacts" / "track_a"
CASES = [f"E{i:02d}" for i in range(1, 13)]
VARIANTS = ("original", "optimized")
REPEATS = 3
RUN_MANIFEST = "_run_manifest.json"
EMPTY_ERR_PREFIX = "empty content"
EMPTY_SHA256 = hashlib.sha256(b"").hexdigest()

sys.path.insert(0, str(ROOT / "prompt_lab"))


def canon_bytes(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha_obj(obj):
    return hashlib.sha256(canon_bytes(obj)).hexdigest()


def sha_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_hash_variants(path):
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    crlf = lf.replace(b"\n", b"\r\n")
    return {hashlib.sha256(raw).hexdigest(), hashlib.sha256(lf).hexdigest(), hashlib.sha256(crlf).hexdigest()}


def file_size_variants(path):
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    return {len(raw), len(lf), len(lf.replace(b"\n", b"\r\n"))}


def hash_matches(path, expected):
    return expected in file_hash_variants(path)


def load_empty_runs(artifacts_dir):
    path = Path(artifacts_dir) / RUN_MANIFEST
    if not path.exists():
        return set()
    doc = json.loads(path.read_text(encoding="utf-8"))
    out = set()
    for item in doc.get("runs") or []:
        if item.get("status") == "error" and str(item.get("error", "")).startswith(EMPTY_ERR_PREFIX):
            out.add(f"{item.get('case_id')}/{item.get('variant')}/run{item.get('run')}")
    return out


def load_grader(module_name):
    return importlib.import_module(module_name or "run_ab")


def summarize(passes):
    return {
        "passes": passes,
        "pass_at_3": 1.0 if any(passes) else 0.0,
        "pass_caret_3": 1.0 if all(passes) else 0.0,
    }


def aggregate(results):
    summary = {}
    for variant in VARIANTS:
        cells = [results[c][variant] for c in CASES]
        summary[variant] = {
            "pass_at_3_mean": round(sum(c["pass_at_3"] for c in cells) / len(CASES), 4),
            "pass_caret_3_mean": round(sum(c["pass_caret_3"] for c in cells) / len(CASES), 4),
            "fully_passed_cases": sum(1 for c in cells if c["pass_caret_3"] == 1.0),
        }
    summary["delta"] = {
        "pass_at_3_mean": round(summary["optimized"]["pass_at_3_mean"] - summary["original"]["pass_at_3_mean"], 4),
        "pass_caret_3_mean": round(summary["optimized"]["pass_caret_3_mean"] - summary["original"]["pass_caret_3_mean"], 4),
    }
    return summary


def collect(artifacts_dir, grader=None):
    grader = grader or load_grader("run_ab")
    artifacts_dir = Path(artifacts_dir)
    empty_runs = load_empty_runs(artifacts_dir)
    results = {}
    run_paths = []
    missing = []
    for case_id in CASES:
        results[case_id] = {}
        for variant in VARIANTS:
            passes = []
            for index in range(1, REPEATS + 1):
                path = artifacts_dir / case_id / variant / f"run{index}.txt"
                try:
                    rel = path.relative_to(ROOT).as_posix()
                except ValueError:
                    rel = path.as_posix()
                key = f"{case_id}/{variant}/run{index}"
                if path.exists() and path.read_text(encoding="utf-8").strip():
                    text = path.read_text(encoding="utf-8")
                elif key in empty_runs:
                    text = ""
                else:
                    missing.append(rel)
                    continue
                passes.append(bool(grader.check_response(case_id, text)["passed"]))
                run_paths.append(rel)
            results[case_id][variant] = summarize(passes)
    return results, run_paths, missing


def build_manifest(artifacts_dir, prereg_sha):
    artifacts_dir = Path(artifacts_dir)
    empty_runs = load_empty_runs(artifacts_dir)
    entries = []
    prev = "0" * 64
    for case_id in CASES:
        for variant in VARIANTS:
            for index in range(1, REPEATS + 1):
                rel = f"{case_id}/{variant}/run{index}.txt"
                path = artifacts_dir / rel
                if path.exists():
                    digest = sha_file(path)
                    size = path.stat().st_size
                    empty = False
                elif f"{case_id}/{variant}/run{index}" in empty_runs:
                    digest = EMPTY_SHA256
                    size = 0
                    empty = True
                else:
                    raise FileNotFoundError(f"缺少输出且 runner manifest 无 empty content 记录: {rel}")
                entry = {
                    "index": len(entries) + 1,
                    "path": rel,
                    "bytes": size,
                    "sha256": digest,
                    "prev_sha256": prev,
                }
                if empty:
                    entry["empty_response"] = True
                entry["entry_sha256"] = hashlib.sha256(f"{prev}|{rel}|{digest}".encode("utf-8")).hexdigest()
                prev = entry["entry_sha256"]
                entries.append(entry)
    requests = []
    for case_id in CASES:
        for variant in VARIANTS:
            rel = f"{case_id}/{variant}/request.json"
            path = artifacts_dir / rel
            if path.exists():
                requests.append({"path": rel, "bytes": path.stat().st_size, "sha256": sha_file(path)})
    return {
        "schema": "personal_ab_output_hashes/v1",
        "algorithm": "sha256",
        "generated_on": date.today().isoformat(),
        "operator": "assistant",
        "prereg_sha256": prereg_sha,
        "count": len(entries),
        "root_sha256": prev,
        "entries": entries,
        "requests": requests,
    }


def verify_manifest(artifacts_dir, manifest, prereg_sha):
    errors = []
    if manifest.get("schema") != "personal_ab_output_hashes/v1":
        errors.append("manifest schema 不匹配")
    if manifest.get("algorithm") != "sha256":
        errors.append("manifest algorithm 必须是 sha256")
    if manifest.get("prereg_sha256") != prereg_sha:
        errors.append("manifest.prereg_sha256 与预注册快照不一致")
    entries = manifest.get("entries") or []
    if len(entries) != len(CASES) * len(VARIANTS) * REPEATS:
        errors.append(f"manifest 条目数应为 72，实际 {len(entries)}")
        return errors
    prev = "0" * 64
    empty_runs = load_empty_runs(artifacts_dir)
    expected = [(c, v, i) for c in CASES for v in VARIANTS for i in (1, 2, 3)]
    for pos, entry in enumerate(entries):
        c, v, i = expected[pos]
        rel = f"{c}/{v}/run{i}.txt"
        path = artifacts_dir / rel
        if entry.get("index") != pos + 1 or entry.get("path") != rel:
            errors.append(f"manifest 第 {pos + 1} 项顺序或路径不对")
            continue
        if entry.get("prev_sha256") != prev:
            errors.append(f"manifest 链在 {rel} 断开（prev 不一致）")
        if entry.get("empty_response") is True:
            if path.exists():
                errors.append(f"清单标记为空回答但文件存在: {rel}")
            elif f"{c}/{v}/run{i}" not in empty_runs:
                errors.append(f"清单标记为空回答但 runner manifest 无 empty content 记录: {rel}")
            if entry.get("bytes") != 0 or entry.get("sha256") != EMPTY_SHA256:
                errors.append(f"空回答条目的字节数或哈希不对: {rel}")
            digest = EMPTY_SHA256
        else:
            if not path.exists():
                errors.append(f"缺少输出文件 {rel}")
                continue
            recorded = entry.get("sha256")
            if recorded not in file_hash_variants(path):
                errors.append(f"输出哈希不一致（文件被改动）: {rel}")
            if entry.get("bytes") not in file_size_variants(path):
                errors.append(f"输出字节数不一致: {rel}")
            digest = recorded or sha_file(path)
        expected_entry = hashlib.sha256(f"{prev}|{rel}|{digest}".encode("utf-8")).hexdigest()
        if entry.get("entry_sha256") != expected_entry:
            errors.append(f"manifest 条目哈希不一致: {rel}")
        prev = expected_entry
    if manifest.get("root_sha256") != prev:
        errors.append("manifest.root_sha256 与链尾不一致")
    reqs = manifest.get("requests") or []
    if len(reqs) != len(CASES) * len(VARIANTS):
        errors.append(f"manifest 请求条目数应为 24，实际 {len(reqs)}")
    for req in reqs:
        path = artifacts_dir / req.get("path", "")
        if not path.exists():
            errors.append(f"缺少请求文件 {req.get('path')}")
        elif req.get("sha256") not in file_hash_variants(path):
            errors.append(f"请求哈希不一致（文件被改动）: {req.get('path')}")
    return errors


def verify_integrity(doc):
    errors = []
    integrity = doc.get("integrity") or {}
    if integrity.get("schema") != "personal_ab_integrity/v1":
        errors.append("integrity.schema 必须为 personal_ab_integrity/v1")
        return errors
    prereg_rel = integrity.get("prereg_file", "")
    prereg_path = ROOT / prereg_rel
    if not prereg_path.exists():
        errors.append(f"缺少预注册快照: {prereg_rel}")
        return errors
    snapshot = json.loads(prereg_path.read_text(encoding="utf-8"))
    recomputed = sha_obj({k: v for k, v in snapshot.items() if k != "prereg_sha256"})
    if snapshot.get("prereg_sha256") != recomputed:
        errors.append("预注册快照内部哈希不一致（快照被改动）")
    if integrity.get("prereg_sha256") != recomputed:
        errors.append("预注册快照哈希与 track 记录不一致（快照被改动）")
    if snapshot.get("model") != doc.get("model"):
        errors.append("track.model 与预注册快照不一致（冻结后被改动）")
    if snapshot.get("prereg") != doc.get("prereg"):
        errors.append("track.prereg 与预注册快照不一致（冻结后被改动）")
    for key in ("cases_file", "grader_file"):
        rel = snapshot.get(key, "")
        path = ROOT / rel
        if not path.exists():
            errors.append(f"预注册引用的文件不存在: {rel}")
            continue
        variants = file_hash_variants(path)
        if snapshot.get(key.replace("_file", "_sha256")) not in variants:
            errors.append(f"{rel} 的哈希与预注册快照不一致（断言或评分脚本被改动）")
        if integrity.get(key.replace("_file", "_sha256")) not in variants:
            errors.append(f"track.integrity 的 {key} 哈希与当前文件不一致")
    for rel, digest in (snapshot.get("extra_files") or {}).items():
        path = ROOT / rel
        if not path.exists():
            errors.append(f"预注册引用的扩展文件不存在: {rel}")
            continue
        variants = file_hash_variants(path)
        if digest not in variants:
            errors.append(f"{rel} 的哈希与预注册快照不一致（扩展断言或评分脚本被改动）")
        if (integrity.get("extra_files") or {}).get(rel) not in variants:
            errors.append(f"track.integrity 的扩展文件哈希与当前文件不一致: {rel}")
    return errors


def tally(track_path=TRACK, artifacts_dir=ARTIFACTS, module_name=""):
    track_path = Path(track_path).resolve()
    artifacts_dir = Path(artifacts_dir).resolve()
    doc = json.loads(track_path.read_text(encoding="utf-8"))
    errors = verify_integrity(doc)
    if errors:
        return {"ok": False, "errors": errors}
    if doc.get("prereg_frozen") is not True:
        return {"ok": False, "error": "prereg_frozen 不是 true：先把模型、参数与判据冻结再跑并统计"}
    if not str(doc.get("model", {}).get("name", "")).strip():
        return {"ok": False, "error": "model.name 为空：先填写真实模型名"}
    integrity = doc["integrity"]
    grader_module = module_name or integrity.get("grader_module") or "run_ab"
    grader = load_grader(grader_module)
    results, run_paths, missing = collect(artifacts_dir, grader)
    if missing:
        return {"ok": False, "missing_count": len(missing), "missing_sample": missing[:12]}
    prereg_sha = integrity["prereg_sha256"]
    manifest = build_manifest(artifacts_dir, prereg_sha)
    manifest_errors = verify_manifest(artifacts_dir, manifest, prereg_sha)
    if manifest_errors:
        return {"ok": False, "errors": manifest_errors}
    manifest_path = artifacts_dir / "output_hashes.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    doc["runs"] = sorted(run_paths)
    doc["results"] = results
    doc["summary"] = aggregate(results)
    integrity["manifest_file"] = manifest_path.relative_to(ROOT).as_posix()
    integrity["manifest_sha256"] = sha_file(manifest_path)
    integrity["root_sha256"] = manifest["root_sha256"]
    integrity["output_count"] = manifest["count"]
    integrity["requests_count"] = len(manifest["requests"])
    integrity["grader_module"] = grader_module
    doc["status"] = "ready"
    doc["passed"] = True
    doc["updated_on"] = date.today().isoformat()
    track_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "summary": doc["summary"], "status": "ready", "root_sha256": manifest["root_sha256"], "manifest_sha256": integrity["manifest_sha256"]}


def check(track_path=TRACK, artifacts_dir=ARTIFACTS, module_name=""):
    track_path = Path(track_path).resolve()
    artifacts_dir = Path(artifacts_dir).resolve()
    doc = json.loads(track_path.read_text(encoding="utf-8"))
    errors = verify_integrity(doc)
    integrity = doc.get("integrity") or {}
    grader = load_grader(module_name or integrity.get("grader_module") or "run_ab")
    results, run_paths, missing = collect(artifacts_dir, grader)
    if missing:
        errors.append(f"缺少 {len(missing)} 份输出，示例 {missing[:3]}")
    manifest_rel = integrity.get("manifest_file", "")
    manifest_path = ROOT / manifest_rel
    if not manifest_rel or not manifest_path.exists():
        errors.append("缺少 output_hashes.json 哈希清单")
    else:
        if not hash_matches(manifest_path, integrity.get("manifest_sha256")):
            errors.append("output_hashes.json 文件哈希与 track.integrity 不一致（清单被改动）")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        errors.extend(verify_manifest(artifacts_dir, manifest, integrity.get("prereg_sha256", "")))
    if not missing:
        expected_summary = aggregate(results)
        if doc.get("summary") != expected_summary:
            errors.append("summary 与 72 份输出重算结果不一致")
        if not manifest_path.exists() or integrity.get("root_sha256") != json.loads(manifest_path.read_text(encoding="utf-8")).get("root_sha256"):
            errors.append("root_sha256 与清单不一致")
    return {"ok": not errors, "present": len(run_paths), "expected": len(CASES) * len(VARIANTS) * REPEATS, "missing_count": len(missing), "missing_sample": missing[:12], "errors": errors}


def selftest():
    assert summarize([True, False, True]) == {"passes": [True, False, True], "pass_at_3": 1.0, "pass_caret_3": 0.0}
    assert summarize([True, True, True])["pass_caret_3"] == 1.0
    assert summarize([False, False, False])["pass_at_3"] == 0.0
    fake = {c: {v: summarize([True, False, True]) for v in VARIANTS} for c in CASES}
    summary = aggregate(fake)
    assert summary["original"] == summary["optimized"]
    assert summary["delta"]["pass_at_3_mean"] == 0.0
    assert summary["original"]["fully_passed_cases"] == 0
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for c in CASES:
            for v in VARIANTS:
                cell = tmp_path / c / v
                cell.mkdir(parents=True)
                (cell / "request.json").write_text("{}", encoding="utf-8")
                for i in range(1, 4):
                    (cell / f"run{i}.txt").write_text(f"{c}-{v}-{i}", encoding="utf-8")
        manifest = build_manifest(tmp_path, "p" * 64)
        assert not verify_manifest(tmp_path, manifest, "p" * 64)
        assert verify_manifest(tmp_path, manifest, "q" * 64)
        (tmp_path / "E01" / "original" / "run1.txt").write_text("tampered", encoding="utf-8")
        assert verify_manifest(tmp_path, manifest, "p" * 64)
        doc_bad = {"model": {"name": "m"}, "prereg": {"repeats": 3}, "integrity": {"schema": "personal_ab_integrity/v1", "prereg_file": str(tmp_path / "x.json"), "prereg_sha256": "bad"}}
        assert verify_integrity(doc_bad)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        for c in CASES:
            for v in VARIANTS:
                cell = tmp_path / c / v
                cell.mkdir(parents=True)
                (cell / "request.json").write_text("{}", encoding="utf-8")
                for i in range(1, 4):
                    (cell / f"run{i}.txt").write_text(f"{c}-{v}-{i}", encoding="utf-8")
        (tmp_path / "E06" / "original" / "run2.txt").unlink()
        (tmp_path / "E06" / "original" / "run3.txt").unlink()
        run_doc = {"schema": "personal_ab_manifest/v1", "runs": [
            {"case_id": "E06", "variant": "original", "run": 2, "status": "error", "error": "empty content; thinking_chars=3752; done_reason=length"},
            {"case_id": "E06", "variant": "original", "run": 3, "status": "error", "error": "empty content; thinking_chars=3752; done_reason=length"},
        ]}
        run_path = tmp_path / RUN_MANIFEST
        run_path.write_text(json.dumps(run_doc, ensure_ascii=False), encoding="utf-8")
        results, run_paths, missing = collect(tmp_path)
        assert not missing and len(run_paths) == 72
        assert results["E06"]["original"]["passes"] == [False, False, False]
        manifest = build_manifest(tmp_path, "p" * 64)
        assert not verify_manifest(tmp_path, manifest, "p" * 64)
        empt = [e for e in manifest["entries"] if e.get("empty_response")]
        assert len(empt) == 2 and empt[0]["bytes"] == 0 and empt[0]["sha256"] == EMPTY_SHA256
        run_doc["runs"] = [r for r in run_doc["runs"] if r.get("run") != 3]
        run_path.write_text(json.dumps(run_doc, ensure_ascii=False), encoding="utf-8")
        assert verify_manifest(tmp_path, manifest, "p" * 64)
    print(json.dumps({"selftest": "ok", "cells": len(CASES) * len(VARIANTS), "repeats": REPEATS, "hash_chain": "sha256", "empty_response": "ok"}, ensure_ascii=False))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--track", default=str(TRACK))
    parser.add_argument("--artifacts", default=str(ARTIFACTS))
    parser.add_argument("--module", default="")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    if args.check:
        result = check(Path(args.track), Path(args.artifacts), args.module)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get("ok") else 1
    result = tally(Path(args.track), Path(args.artifacts), args.module)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())