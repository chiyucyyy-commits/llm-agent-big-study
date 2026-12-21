import argparse
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
URL_RE = re.compile(r"https?://[^\s<>\"'\)\]]+")
TRIM = ".,;:!?，。；：！？、"


def clean_url(url):
    return url.strip().rstrip(TRIM)


def collect_from_text(text):
    return [clean_url(m) for m in URL_RE.findall(text)]


def collect_from_obj(obj):
    found = []
    if isinstance(obj, str):
        found.extend(collect_from_text(obj))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(collect_from_obj(item))
    elif isinstance(obj, dict):
        for value in obj.values():
            found.extend(collect_from_obj(value))
    return found


def probe(url, timeout):
    started = time.time()
    headers = {"User-Agent": "Mozilla/5.0 (compatible; link-reachability-check/1.0)"}
    try:
        response = requests.get(url, headers=headers, timeout=timeout, stream=True, allow_redirects=True)
        status = response.status_code
        response.close()
        return {"url": url, "status": status, "ok": 200 <= status < 400, "final_url": response.url, "elapsed_seconds": round(time.time() - started, 2), "error": ""}
    except Exception as exc:
        return {"url": url, "status": None, "ok": False, "final_url": "", "elapsed_seconds": round(time.time() - started, 2), "error": f"{type(exc).__name__}: {str(exc)[:160]}"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--markdown", action="append", default=[])
    parser.add_argument("--json", action="append", default=[])
    parser.add_argument("--out", default="evidence/link_reachability.json")
    parser.add_argument("--timeout", type=int, default=8)
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    urls = []
    sources = []
    for rel in args.markdown:
        path = ROOT / rel
        if path.exists():
            urls.extend(collect_from_text(path.read_text(encoding="utf-8")))
            sources.append(rel)
    for rel in args.json:
        path = ROOT / rel
        if path.exists():
            urls.extend(collect_from_obj(json.loads(path.read_text(encoding="utf-8"))))
            sources.append(rel)
    unique = []
    seen = set()
    for url in urls:
        if url not in seen:
            seen.add(url)
            unique.append(url)
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(probe, url, args.timeout) for url in unique]
        for future in as_completed(futures):
            results.append(future.result())
    order = {url: index for index, url in enumerate(unique)}
    results.sort(key=lambda item: order[item["url"]])
    report = {
        "schema": "link_reachability/v1",
        "checked_on": date.today().isoformat(),
        "operator": "assistant",
        "note": "脚本按当时网络环境做 HTTP GET 探测并记录状态码；仅表示探测时点可达性，不改变 sources.md 或台账的既有核验结论。",
        "source_files": sources,
        "timeout_seconds": args.timeout,
        "total": len(results),
        "reachable": sum(1 for r in results if r["ok"]),
        "unreachable": sum(1 for r in results if not r["ok"]),
        "results": results,
    }
    out_path = ROOT / args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "total": report["total"], "reachable": report["reachable"], "unreachable": report["unreachable"], "out": args.out}, ensure_ascii=False))


if __name__ == "__main__":
    main()