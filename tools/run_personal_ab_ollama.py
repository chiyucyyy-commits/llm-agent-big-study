import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "prompt_lab"))
import run_ab


def call_model(url, payload, timeout, retries=2):
    last_error = None
    for attempt in range(retries + 1):
        started = time.time()
        try:
            response = requests.post(url, json=payload, timeout=timeout)
            elapsed = round(time.time() - started, 2)
            if response.status_code != 200:
                last_error = f"HTTP {response.status_code}: {response.text[:200]}"
                time.sleep(2)
                continue
            data = response.json()
            message = data.get("message") or {}
            content = (message.get("content") or "").strip()
            thinking = message.get("thinking") or ""
            if not content:
                last_error = f"empty content; thinking_chars={len(thinking)}; done_reason={data.get('done_reason')}"
                time.sleep(2)
                continue
            usage = {
                "prompt_tokens": data.get("prompt_eval_count"),
                "completion_tokens": data.get("eval_count"),
            }
            return content, elapsed, usage, data.get("model", ""), len(thinking), data.get("done_reason", "")
        except Exception as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            time.sleep(2)
    raise RuntimeError(last_error)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--track", required=True)
    parser.add_argument("--artifacts", required=True)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--only-case", default="")
    parser.add_argument("--only-variant", default="")
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args()

    track_path = Path(args.track).resolve()
    artifacts_dir = Path(args.artifacts).resolve()
    doc = json.loads(track_path.read_text(encoding="utf-8"))
    if doc.get("prereg_frozen") is not True:
        raise SystemExit("prereg_frozen 不是 true，拒绝运行")
    model = doc.get("model", {})
    model_name = str(model.get("name", "")).strip()
    endpoint = str(model.get("endpoint", "")).strip().rstrip("/")
    if not model_name or not endpoint:
        raise SystemExit("model.name 或 model.endpoint 为空")
    url = endpoint + "/api/chat"
    params = model.get("params") or {}
    temperature = params.get("temperature", 0)
    max_tokens = params.get("max_tokens", 768)
    think = params.get("think")
    repeats = int(doc.get("prereg", {}).get("repeats", 3))
    cases = [c["id"] for c in run_ab.CASES_DOC["cases"]]
    variants = ["original", "optimized"]
    if args.only_case:
        cases = [args.only_case]
    if args.only_variant:
        variants = [args.only_variant]

    manifest_path = artifacts_dir / "_run_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"schema": "personal_ab_manifest/v1", "runs": []}
    done = 0
    skipped = 0
    failed = 0
    total = len(cases) * len(variants) * repeats
    for case_id in cases:
        for variant in variants:
            request_doc = run_ab.build_request(case_id, variant)
            payload = {
                "model": model_name,
                "messages": request_doc["messages"],
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            }
            if think is not None:
                payload["think"] = think
            cell_dir = artifacts_dir / case_id / variant
            cell_dir.mkdir(parents=True, exist_ok=True)
            (cell_dir / "request.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            for index in range(1, repeats + 1):
                out_path = cell_dir / f"run{index}.txt"
                if out_path.exists() and out_path.read_text(encoding="utf-8").strip() and not args.force:
                    skipped += 1
                    print(f"[skip] {case_id}/{variant}/run{index}", flush=True)
                    continue
                try:
                    content, elapsed, usage, served_model, thinking_chars, done_reason = call_model(url, payload, args.timeout)
                except Exception as exc:
                    failed += 1
                    record = {
                        "case_id": case_id,
                        "variant": variant,
                        "run": index,
                        "status": "error",
                        "error": str(exc)[:300],
                        "finished_at": datetime.now().isoformat(timespec="seconds"),
                    }
                    manifest["runs"] = [r for r in manifest["runs"] if not (r.get("case_id") == case_id and r.get("variant") == variant and r.get("run") == index)]
                    manifest["runs"].append(record)
                    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    print(f"[error] {case_id}/{variant}/run{index}: {record['error']}", flush=True)
                    continue
                out_path.write_text(content + "\n", encoding="utf-8")
                done += 1
                record = {
                    "case_id": case_id,
                    "variant": variant,
                    "run": index,
                    "status": "ok",
                    "elapsed_seconds": elapsed,
                    "chars": len(content),
                    "thinking_chars": thinking_chars,
                    "done_reason": done_reason,
                    "prompt_tokens": usage.get("prompt_tokens"),
                    "completion_tokens": usage.get("completion_tokens"),
                    "served_model": served_model,
                    "finished_at": datetime.now().isoformat(timespec="seconds"),
                }
                manifest["runs"] = [r for r in manifest["runs"] if not (r.get("case_id") == case_id and r.get("variant") == variant and r.get("run") == index)]
                manifest["runs"].append(record)
                manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                print(f"[ok] {done}/{total} {case_id}/{variant}/run{index} {elapsed}s chars={len(content)} tokens={usage.get('completion_tokens')}", flush=True)
    print(json.dumps({"done": done, "skipped": skipped, "failed": failed, "total": total}, ensure_ascii=False), flush=True)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())