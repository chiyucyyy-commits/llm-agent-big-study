#!/usr/bin/env python3
"""OCR helper for screenshot-based prompt intake.

Uses a local Ollama vision model to transcribe an image and optionally compares
the transcription with a manual reference. Output is a JSON sidecar; this tool
never edits the intake ledger directly.
"""
import argparse
import base64
import difflib
import hashlib
import io
import json
import re
import sys
import time
import urllib.request
from pathlib import Path


DEFAULT_PROMPT = (
    "Transcribe every visible word of the prompt in this image exactly as written. "
    "Preserve line breaks, labels, punctuation, and order. Output plain text only, "
    "with no summary, no markdown fences, and no commentary."
)


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", " ", text)
    return " ".join(text.split())


def compare_texts(reference, hypothesis):
    ref_norm = normalize_text(reference)
    hyp_norm = normalize_text(hypothesis)
    ref_words = ref_norm.split()
    hyp_words = hyp_norm.split()
    word_similarity = round(
        difflib.SequenceMatcher(None, ref_words, hyp_words, autojunk=False).ratio(), 4
    )
    char_similarity = round(
        difflib.SequenceMatcher(None, ref_norm, hyp_norm, autojunk=False).ratio(), 4
    )
    ref_lines = [normalize_text(line) for line in reference.splitlines()]
    hyp_norm_lines = {normalize_text(line) for line in hypothesis.splitlines()}
    ref_lines = [line for line in ref_lines if line]
    exact_lines = sum(1 for line in ref_lines if line in hyp_norm_lines)
    return {
        "reference_chars": len(reference),
        "hypothesis_chars": len(hypothesis),
        "reference_words": len(ref_words),
        "hypothesis_words": len(hyp_words),
        "word_similarity": word_similarity,
        "char_similarity": char_similarity,
        "reference_nonempty_lines": len(ref_lines),
        "exact_normalized_lines": exact_lines,
        "exact_line_rate": round(exact_lines / max(len(ref_lines), 1), 4),
    }


def image_info(image_path):
    data = Path(image_path).read_bytes()
    info = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    try:
        from PIL import Image

        with Image.open(io.BytesIO(data)) as image:
            info["width"] = image.width
            info["height"] = image.height
            info["format"] = image.format
    except Exception as exc:
        info["image_read_error"] = type(exc).__name__
    return data, info


def call_ollama(image_path, model, endpoint, prompt, num_predict, timeout, think):
    data, info = image_info(image_path)
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt,
                "images": [base64.b64encode(data).decode("ascii")],
            }
        ],
        "stream": False,
        "options": {
            "temperature": 0,
            "num_predict": num_predict,
            "num_ctx": 8192,
        },
    }
    if think is not None:
        payload["think"] = think
    started = time.time()
    request = urllib.request.Request(
        endpoint.rstrip("/") + "/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8"))
    elapsed = round(time.time() - started, 2)
    message = body.get("message", {})
    return {
        "model": model,
        "served_model": body.get("model", model),
        "endpoint_type": "ollama_native_chat",
        "prompt": prompt,
        "think": think,
        "num_predict": num_predict,
        "elapsed_seconds": elapsed,
        "done_reason": body.get("done_reason", ""),
        "prompt_tokens": body.get("prompt_eval_count"),
        "completion_tokens": body.get("eval_count"),
        "thinking_chars": len(body.get("message", {}).get("thinking") or ""),
        "raw_text": message.get("content", "") or "",
        "image": info,
    }


def selftest():
    reference = "Line one: alpha beta.\nLine two: gamma delta!"
    exact = "Line one: alpha beta.\nLine two: gamma delta!"
    noisy = "Line one alpha beta line two gamma"
    first = compare_texts(reference, exact)
    second = compare_texts(reference, noisy)
    assert first["word_similarity"] == 1.0
    assert first["exact_line_rate"] == 1.0
    assert second["word_similarity"] < 1.0
    assert normalize_text("A-b") == "a b"
    print(json.dumps({"selftest": "pass", "checks": 4}, ensure_ascii=False))
    return 0


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image")
    parser.add_argument("--out")
    parser.add_argument("--reference-file")
    parser.add_argument("--model", default="minicpm-v:8b")
    parser.add_argument("--endpoint", default="http://127.0.0.1:11434")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("--num-predict", type=int, default=2048)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--think", choices=["auto", "true", "false"], default="auto")
    parser.add_argument("--selftest", action="store_true")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.selftest:
        return selftest()
    if not args.image or not args.out:
        raise SystemExit("--image and --out are required unless --selftest is used")
    think = None if args.think == "auto" else args.think == "true"
    result = call_ollama(
        args.image,
        args.model,
        args.endpoint,
        args.prompt,
        args.num_predict,
        args.timeout,
        think,
    )
    result["schema"] = "ocr_screenshot_intake/v1"
    result["checked_on"] = "2026-12-21"
    result["helper"] = "tools/ocr_screenshot_intake.py"
    if args.reference_file:
        reference = Path(args.reference_file).read_text(encoding="utf-8")
        result["comparison"] = compare_texts(reference, result["raw_text"])
        result["reference"] = {
            "chars": len(reference),
            "sha256": sha256_file(args.reference_file),
        }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    summary = {
        "out": str(out_path),
        "elapsed_seconds": result["elapsed_seconds"],
        "raw_chars": len(result["raw_text"]),
        "done_reason": result["done_reason"],
    }
    if "comparison" in result:
        summary["comparison"] = result["comparison"]
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())