import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "evidence" / "personal_runs"
ARTIFACTS = RUNS / "artifacts"
LAB = ROOT / "prompt_lab"
ALLOWED_STATUS = {"not_started", "in_progress", "ready"}
ALLOWED_OWNER = {"用户本人", "助手（本机代跑）"}
ALLOWED_OPERATOR = {"user", "assistant"}
ALLOWED_REVIEW = {"pending", "reviewed", "not_required"}
TRACK_FILES = {
    "A": "track_a_blackbox_ab.json",
    "B": "track_b_agent_team.json",
    "C": "track_c_hello_agents.json",
}
PINNED_COMMIT = "8e7cfaac1449512e12d85d8bf10271bfa39a8b9e"
TRACK_A_CASES = [f"E{i:02d}" for i in range(1, 13)]
TRACK_A_VARIANTS = ("original", "optimized")
TRACK_B_FILES = ("team.md", "run_log.md", "lessons.md", "task_output.md")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_rel_artifact(rel_path, errors, where):
    if not isinstance(rel_path, str) or not rel_path.strip():
        errors.append(f"{where}: 缺少产物路径")
        return None
    candidate = (ROOT / rel_path).resolve()
    artifacts_root = ARTIFACTS.resolve()
    if artifacts_root not in candidate.parents and candidate != artifacts_root:
        errors.append(f"{where}: 产物必须位于 evidence/personal_runs/artifacts 下: {rel_path}")
        return None
    if not candidate.exists() or candidate.stat().st_size == 0:
        errors.append(f"{where}: 产物不存在或为空: {rel_path}")
        return None
    return candidate


def check_common(track, doc, errors):
    if doc.get("schema") != "personal_path_run/v1":
        errors.append(f"track {track}: schema 必须为 personal_path_run/v1")
    if doc.get("track") != track:
        errors.append(f"track {track}: track 字段不匹配")
    if doc.get("owner") not in ALLOWED_OWNER:
        errors.append(f"track {track}: owner 必须是 用户本人 或 助手（本机代跑）")
    status = doc.get("status")
    if status not in ALLOWED_STATUS:
        errors.append(f"track {track}: status 越界 {status}")
        return None
    operator = doc.get("operator")
    review_status = doc.get("review_status")
    if status == "not_started":
        if doc.get("passed") is not None:
            errors.append(f"track {track}: not_started 时 passed 必须为 null")
        if doc.get("notes") not in ("", None):
            errors.append(f"track {track}: not_started 时 notes 必须为空")
        if doc.get("updated_on") not in ("", None):
            errors.append(f"track {track}: not_started 时 updated_on 必须为空")
        if operator not in ("", None) or review_status not in ("", None):
            errors.append(f"track {track}: not_started 时 operator 与 review_status 必须为空")
        return status
    if operator not in ALLOWED_OPERATOR:
        errors.append(f"track {track}: operator 必须是 user 或 assistant")
    if review_status not in ALLOWED_REVIEW:
        errors.append(f"track {track}: review_status 越界 {review_status}")
    if operator == "assistant":
        if doc.get("owner") != "助手（本机代跑）":
            errors.append(f"track {track}: operator=assistant 时 owner 必须是 助手（本机代跑）")
        if not str(doc.get("execution_note", "") or "").strip():
            errors.append(f"track {track}: operator=assistant 时 execution_note 不能为空")
    if operator == "user" and doc.get("owner") != "用户本人":
        errors.append(f"track {track}: operator=user 时 owner 必须是 用户本人")
    if review_status == "reviewed":
        if not str(doc.get("reviewed_on", "") or "").strip():
            errors.append(f"track {track}: review_status=reviewed 时 reviewed_on 不能为空")
        if not str(doc.get("reviewer", "") or "").strip():
            errors.append(f"track {track}: review_status=reviewed 时 reviewer 不能为空")
    return status


def tally_cell(case_id, texts):
    passes = []
    for text in texts:
        result = run_ab.check_response(case_id, text)
        passes.append(bool(result["passed"]))
    pass_at_n = 1.0 if any(passes) else 0.0
    pass_caret_n = 1.0 if all(passes) else 0.0
    return passes, pass_at_n, pass_caret_n


def check_track_a(doc, status, errors):
    if status == "not_started":
        if doc.get("runs") not in ([], None):
            errors.append("track A: not_started 时 runs 必须为空")
        if doc.get("results") not in ({}, None):
            errors.append("track A: not_started 时 results 必须为空")
        if doc.get("summary") not in ({}, None):
            errors.append("track A: not_started 时 summary 必须为空")
        model = doc.get("model", {})
        if any(str(model.get(k, "") or "").strip() for k in ("name", "access", "endpoint", "notes")):
            errors.append("track A: not_started 时 model 字段必须为空")
        if doc.get("prereg_frozen") is not False:
            errors.append("track A: not_started 时 prereg_frozen 必须为 false")
        return
    if status == "in_progress":
        if doc.get("passed") is not None:
            errors.append("track A: in_progress 时 passed 必须为 null")
        return
    model = doc.get("model", {})
    if not str(model.get("name", "")).strip():
        errors.append("track A: ready 时必须填写真实模型名")
    if model.get("access") not in ("api", "local"):
        errors.append("track A: access 必须是 api 或 local")
    if doc.get("prereg_frozen") is not True:
        errors.append("track A: ready 时 prereg_frozen 必须为 true")
    results = doc.get("results") or {}
    summary = doc.get("summary") or {}
    for case_id in TRACK_A_CASES:
        for variant in TRACK_A_VARIANTS:
            cell = results.get(case_id, {}).get(variant)
            if not cell:
                errors.append(f"track A: 缺少结果 {case_id}/{variant}")
                continue
            texts = []
            for index in range(1, 4):
                rel = f"evidence/personal_runs/artifacts/track_a/{case_id}/{variant}/run{index}.txt"
                path = check_rel_artifact(rel, errors, f"track A {case_id}/{variant}")
                if path:
                    texts.append(path.read_text(encoding="utf-8"))
            if len(texts) != 3:
                continue
            passes, pass_at_n, pass_caret_n = tally_cell(case_id, texts)
            if cell.get("passes") != passes:
                errors.append(f"track A: {case_id}/{variant} passes 与原始输出重算不一致")
            if cell.get("pass_at_3") != pass_at_n or cell.get("pass_caret_3") != pass_caret_n:
                errors.append(f"track A: {case_id}/{variant} 指标与重算不一致")
    for variant in TRACK_A_VARIANTS:
        if variant not in summary:
            errors.append(f"track A: summary 缺少 {variant}")
    integrity = doc.get("integrity") or {}
    if integrity.get("schema") != "personal_ab_integrity/v1":
        errors.append("track A: ready 时必须提供 personal_ab_integrity/v1 哈希锚点")
    else:
        import personal_ab_tally
        errors.extend(f"track A 完整性: {e}" for e in personal_ab_tally.verify_integrity(doc))
        manifest_rel = integrity.get("manifest_file", "")
        manifest_path = ROOT / manifest_rel
        if not manifest_rel or not manifest_path.exists():
            errors.append("track A: 缺少 output_hashes.json 哈希清单")
        else:
            if not personal_ab_tally.hash_matches(manifest_path, integrity.get("manifest_sha256")):
                errors.append("track A: output_hashes.json 文件哈希与 track.integrity 不一致")
            manifest = load_json(manifest_path)
            artifacts_dir = ARTIFACTS / "track_a"
            errors.extend(f"track A 哈希链: {e}" for e in personal_ab_tally.verify_manifest(artifacts_dir, manifest, integrity.get("prereg_sha256", "")))
            if manifest.get("root_sha256") != integrity.get("root_sha256"):
                errors.append("track A: root_sha256 与 track.integrity 不一致")
    if doc.get("passed") is not True:
        errors.append("track A: ready 时 passed 必须为 true（表示证据完备且通过校验，不表示哪个变体更优）")


def check_track_b(doc, status, errors):
    if status == "not_started":
        team = doc.get("team", {})
        if str(team.get("name", "") or "").strip() or str(team.get("lead", "") or "").strip() or team.get("members"):
            errors.append("track B: not_started 时 team 必须为空")
        task = doc.get("real_task", {})
        if any(str(task.get(k, "") or "").strip() for k in ("title", "input", "definition_of_done")):
            errors.append("track B: not_started 时 real_task 必须为空")
        if any(bool(v) for v in (doc.get("checklist") or {}).values()):
            errors.append("track B: not_started 时 checklist 必须全为 false")
        if doc.get("artifacts") not in ([], None):
            errors.append("track B: not_started 时 artifacts 必须为空")
        return
    if status == "in_progress":
        if doc.get("passed") is not None:
            errors.append("track B: in_progress 时 passed 必须为 null")
        return
    team = doc.get("team", {})
    if not str(team.get("lead", "")).strip():
        errors.append("track B: ready 时必须写明 lead")
    members = team.get("members") or []
    if len(members) < 2:
        errors.append("track B: ready 时团队成员至少 2 人（不含 lead）")
    for index, member in enumerate(members):
        if not str(member.get("role", "")).strip() or not str(member.get("duty", "")).strip():
            errors.append(f"track B: 成员 {index + 1} 缺少 role 或 duty")
    task = doc.get("real_task", {})
    for key in ("title", "input", "definition_of_done"):
        if not str(task.get(key, "")).strip():
            errors.append(f"track B: ready 时 real_task.{key} 不能为空")
    checklist = doc.get("checklist") or {}
    for key in ("lead_plus_two_members", "team_md_written", "run_log_kept", "lessons_md_written", "real_task_completed", "output_self_reviewed"):
        if checklist.get(key) is not True:
            errors.append(f"track B: ready 时 checklist.{key} 必须为 true")
    expected_user_review = doc.get("review_status") == "reviewed"
    if checklist.get("output_reviewed_by_user") is not expected_user_review:
        errors.append("track B: checklist.output_reviewed_by_user 必须与 review_status 一致（pending 时为 false，reviewed 时为 true）")
    listed = doc.get("artifacts") or []
    if len(listed) < len(TRACK_B_FILES):
        errors.append("track B: artifacts 需列出至少 4 个产物")
    for name in TRACK_B_FILES:
        rel = f"evidence/personal_runs/artifacts/track_b/{name}"
        check_rel_artifact(rel, errors, f"track B {name}")
        if rel not in listed:
            errors.append(f"track B: artifacts 未登记 {rel}")
    if doc.get("passed") is not True:
        errors.append("track B: ready 时 passed 必须为 true")


def check_track_c(doc, status, errors):
    if status == "not_started":
        repo = doc.get("repo", {})
        if str(repo.get("commit", "") or "").strip() and repo.get("commit") != PINNED_COMMIT:
            errors.append("track C: not_started 时 commit 必须为空")
        chapters = doc.get("chapters", {})
        for name in ("chapter4", "chapter7"):
            chapter = chapters.get(name, {})
            if chapter.get("commands") or str(chapter.get("outputs_file", "") or "").strip() or str(chapter.get("reflection", "") or "").strip() or chapter.get("done") is not False:
                errors.append(f"track C: not_started 时 {name} 字段必须为空")
        if any(bool(v) for v in (doc.get("checklist") or {}).values()):
            errors.append("track C: not_started 时 checklist 必须全为 false")
        return
    if status == "in_progress":
        if doc.get("passed") is not None:
            errors.append("track C: in_progress 时 passed 必须为 null")
        return
    repo = doc.get("repo", {})
    if repo.get("commit") != PINNED_COMMIT:
        errors.append(f"track C: ready 时 commit 必须为 {PINNED_COMMIT}")
    chapters = doc.get("chapters") or {}
    for name in ("chapter4", "chapter7"):
        chapter = chapters.get(name, {})
        if chapter.get("done") is not True:
            errors.append(f"track C: ready 时 {name}.done 必须为 true")
        commands = chapter.get("commands") or []
        if len(commands) < 1 or not all(str(c).strip() for c in commands):
            errors.append(f"track C: ready 时 {name}.commands 至少一条非空命令")
        out_rel = chapter.get("outputs_file", "")
        check_rel_artifact(out_rel, errors, f"track C {name}")
        if str(chapter.get("reflection", "") or "").strip() and len(str(chapter.get("reflection", "")).strip()) < 20:
            errors.append(f"track C: {name}.reflection 少于 20 字")
        if not str(chapter.get("reflection", "") or "").strip():
            errors.append(f"track C: ready 时 {name}.reflection 不能为空")
    checklist = doc.get("checklist") or {}
    for key in ("commit_recorded", "commands_recorded", "outputs_saved", "reflection_written"):
        if checklist.get(key) is not True:
            errors.append(f"track C: ready 时 checklist.{key} 必须为 true")
    if doc.get("passed") is not True:
        errors.append("track C: ready 时 passed 必须为 true")


def check_extra_model_track(errors, track, filename, artifacts_subdir):
    path = RUNS / filename
    if not path.exists():
        return None
    label = f"track {track}"
    doc = load_json(path)
    if doc.get("schema") != "personal_path_run/v1":
        errors.append(f"{label}: schema 必须为 personal_path_run/v1")
    if doc.get("track") != track:
        errors.append(f"{label}: track 字段必须为 {track}")
    if doc.get("owner") not in ALLOWED_OWNER or doc.get("operator") not in ALLOWED_OPERATOR:
        errors.append(f"{label}: owner/operator 越界")
    if doc.get("operator") == "assistant" and doc.get("owner") != "助手（本机代跑）":
        errors.append(f"{label}: operator=assistant 时 owner 必须是 助手（本机代跑）")
    if doc.get("review_status") not in ALLOWED_REVIEW:
        errors.append(f"{label}: review_status 越界")
    status = doc.get("status")
    if status not in ("in_progress", "ready"):
        errors.append(f"{label}: status 只能是 in_progress 或 ready（实际 {status}）")
        return {"status": status, "passed": doc.get("passed")}
    if status == "in_progress" and doc.get("passed") is not None:
        errors.append(f"{label}: in_progress 时 passed 必须为 null")
    if status == "ready" and doc.get("passed") is not True:
        errors.append(f"{label}: ready 时 passed 必须为 true（证据完备且自动校验通过）")
    if doc.get("prereg_frozen") is not True:
        errors.append(f"{label}: prereg_frozen 必须为 true")
    if not str(doc.get("model", {}).get("name", "")).strip():
        errors.append(f"{label}: 缺少 model.name")
    integrity = doc.get("integrity") or {}
    if integrity.get("schema") != "personal_ab_integrity/v1":
        errors.append(f"{label}: 缺少 personal_ab_integrity/v1 哈希锚点")
    else:
        import personal_ab_tally as tally_mod
        errors.extend(f"{label} 完整性: {e}" for e in tally_mod.verify_integrity(doc))
        if status != "ready":
            return {"status": status, "passed": None}
        manifest_path = ROOT / integrity.get("manifest_file", "")
        if not integrity.get("manifest_file") or not manifest_path.exists():
            errors.append(f"{label}: 缺少 output_hashes.json 哈希清单")
        else:
            if not tally_mod.hash_matches(manifest_path, integrity.get("manifest_sha256")):
                errors.append(f"{label}: output_hashes.json 文件哈希与 track.integrity 不一致")
            manifest = load_json(manifest_path)
            artifacts_dir = (ARTIFACTS / artifacts_subdir).resolve()
            errors.extend(f"{label} 哈希链: {e}" for e in tally_mod.verify_manifest(artifacts_dir, manifest, integrity.get("prereg_sha256", "")))
            if manifest.get("root_sha256") != integrity.get("root_sha256"):
                errors.append(f"{label}: root_sha256 与 track.integrity 不一致")
        module_name = integrity.get("grader_module") or "run_ab"
        sys.path.insert(0, str(LAB))
        import importlib
        grader = importlib.import_module(module_name)
        results, run_paths, missing = tally_mod.collect((ARTIFACTS / artifacts_subdir).resolve(), grader)
        if missing:
            errors.append(f"{label}: 缺少 {len(missing)} 份输出")
        elif doc.get("results") != results or doc.get("summary") != tally_mod.aggregate(results):
            errors.append(f"{label}: results/summary 与 72 份输出重算不一致")
    return {"status": status, "passed": doc.get("passed")}


def check_v2_assertion(errors):
    path = RUNS / "track_a_v2_assertion.json"
    if not path.exists():
        return None
    doc = load_json(path)
    if doc.get("schema") != "personal_assertion_crosscheck/v1":
        errors.append("v2 断言复核: schema 不匹配")
    if doc.get("operator") != "assistant" or doc.get("review_status") != "pending":
        errors.append("v2 断言复核: operator 必须为 assistant 且 review_status 保持 pending")
    for key in ("cases_file", "grader_file"):
        rel = doc.get(key, "")
        path_rel = ROOT / rel
        if not path_rel.exists():
            errors.append(f"v2 断言复核: 缺少 {rel}")
        elif doc.get(key.replace("_file", "_sha256")) not in load_json_hashes(path_rel):
            errors.append(f"v2 断言复核: {rel} 哈希不一致")
    sys.path.insert(0, str(LAB))
    import importlib
    import personal_ab_tally as tally_mod
    v2 = importlib.import_module("run_ab_v2")
    models = doc.get("models") or {}
    if not models:
        errors.append("v2 断言复核: models 为空")
    for name, block in models.items():
        artifacts_dir = (ROOT / block.get("artifacts_dir", "")).resolve()
        results, run_paths, missing = tally_mod.collect(artifacts_dir, v2)
        if missing:
            errors.append(f"v2 断言复核 {name}: 缺少 {len(missing)} 份输出")
            continue
        if block.get("v2_results") != results or block.get("v2_summary") != tally_mod.aggregate(results):
            errors.append(f"v2 断言复核 {name}: v2_results/v2_summary 与原始输出重算不一致")
    return {"models": list(models), "updated_on": doc.get("updated_on")}


def load_json_hashes(path):
    import hashlib
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(b).hexdigest() for b in (raw, lf, lf.replace(b"\n", b"\r\n"))}


def check_all():
    errors = []
    summary = {}
    global run_ab
    sys.path.insert(0, str(LAB))
    import run_ab as _run_ab
    run_ab = _run_ab
    for track, filename in TRACK_FILES.items():
        path = RUNS / filename
        if not path.exists():
            errors.append(f"缺少模板: {path.relative_to(ROOT).as_posix()}")
            continue
        doc = load_json(path)
        status = check_common(track, doc, errors)
        if status is None:
            continue
        if track == "A":
            check_track_a(doc, status, errors)
        elif track == "B":
            check_track_b(doc, status, errors)
        else:
            check_track_c(doc, status, errors)
        summary[track] = {"status": status, "passed": doc.get("passed")}
    extra_tracks = (
        ("A2", "track_a2_second_model.json", "track_a2"),
        ("A3", "track_a3_third_model.json", "track_a3"),
        ("A4", "track_a4_fourth_model.json", "track_a4"),
    )
    for track, filename, artifacts_subdir in extra_tracks:
        extra = check_extra_model_track(errors, track, filename, artifacts_subdir)
        if extra:
            summary[track] = extra
    v2 = check_v2_assertion(errors)
    if v2:
        summary["v2_assertion"] = v2
    return {"ok": not errors, "tracks": summary, "errors": errors}


def selftest():
    doc = {"schema": "personal_path_run/v1", "track": "A", "owner": "用户本人", "operator": "", "review_status": "", "status": "not_started", "passed": None, "notes": "", "updated_on": "", "runs": [], "results": {}, "summary": {}, "model": {"name": "", "access": "", "endpoint": "", "notes": ""}, "prereg_frozen": False}
    errors = []
    status = check_common("A", doc, errors)
    assert status == "not_started" and not errors
    doc2 = dict(doc, passed=True)
    errors = []
    check_common("A", doc2, errors)
    assert errors
    doc3 = dict(doc, status="done")
    errors = []
    assert check_common("A", doc3, errors) is None
    doc4 = {"schema": "personal_path_run/v1", "track": "A", "owner": "助手（本机代跑）", "operator": "assistant", "review_status": "pending", "execution_note": "助手在本机代跑，非用户亲手", "status": "ready", "passed": True, "notes": "ok", "updated_on": "2026-12-21"}
    errors = []
    assert check_common("A", doc4, errors) == "ready" and not errors
    doc5 = dict(doc4, owner="用户本人")
    errors = []
    check_common("A", doc5, errors)
    assert errors
    doc6 = dict(doc4, execution_note="")
    errors = []
    check_common("A", doc6, errors)
    assert errors
    doc7 = dict(doc, status="in_progress", operator="assistant", review_status="pending", owner="助手（本机代跑）", execution_note="x")
    errors = []
    assert check_common("A", doc7, errors) == "in_progress" and not errors
    print(json.dumps({"selftest": "ok", "tracks": list(TRACK_FILES)}, ensure_ascii=False))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    result = check_all()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())