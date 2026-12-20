import argparse
import json
import time
import urllib.request
from pathlib import Path


def build_prompt(bundle):
    parts = [bundle["instructions"], "", "以下是全部可见材料："]
    for rel in bundle["files"]:
        path = Path(bundle["root"]) / rel
        text = path.read_text(encoding="utf-8")
        parts.append(f"\n===== FILE: {rel} =====\n{text}\n===== END FILE: {rel} =====")
    return "\n".join(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--model", default=None)
    parser.add_argument("--num-ctx", type=int, default=16384)
    args = parser.parse_args()
    bundle = json.loads(Path(args.bundle).read_text(encoding="utf-8"))
    model = args.model or bundle.get("model", "qwen3:4b")
    prompt = build_prompt(bundle)
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "think": bundle.get("think", False),
        "options": {
            "temperature": 0,
            "seed": 42,
            "num_ctx": args.num_ctx,
            "num_predict": bundle.get("num_predict", 2200),
        },
    }
    req = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    started = time.time()
    data = json.loads(urllib.request.urlopen(req, timeout=bundle.get("timeout", 900)).read().decode("utf-8"))
    elapsed = round(time.time() - started, 2)
    result = {
        "model": model,
        "bundle": str(Path(args.bundle).resolve()),
        "files": bundle["files"],
        "prompt_chars": len(prompt),
        "elapsed_sec": elapsed,
        "response": data.get("response", ""),
        "done_reason": data.get("done_reason"),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    out.with_suffix(".txt").write_text(result["response"], encoding="utf-8")
    print(json.dumps({"out": str(out), "model": model, "elapsed_sec": elapsed, "chars": len(result["response"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()