import hashlib
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = Path(os.environ.get("REFERENCE_REPO") or (ROOT.parent / "参考项目"))
OUT = ROOT / "evidence" / "anchor_snapshot.json"
PATTERN = re.compile(r"REF:([A-Za-z0-9_\-./]+?\.(?:py|md)):([0-9,\-]+)")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_specs(spec):
    ranges = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            ranges.append((int(a), int(b)))
        else:
            ranges.append((int(part), int(part)))
    return ranges


def main():
    refs = {}
    for path in list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.json")):
        if path == OUT:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for m in PATTERN.finditer(text):
            rel, spec = m.group(1), m.group(2)
            refs.setdefault(rel, set()).add(spec)

    files = {}
    for rel in sorted(refs):
        path = REPO / rel
        entry = {"exists": path.exists(), "specs": sorted(refs[rel]), "ranges": []}
        if path.exists():
            raw = path.read_text(encoding="utf-8")
            lines = raw.splitlines()
            entry.update({
                "sha256": sha256(path),
                "lines": len(lines),
            })
            for spec in sorted(refs[rel]):
                for start, end in parse_specs(spec):
                    head = [lines[i - 1].strip()[:160] for i in range(start, min(start + 2, end + 1)) if 1 <= i <= len(lines)]
                    tail = [lines[i - 1].strip()[:160] for i in range(max(start, end - 1), end + 1) if 1 <= i <= len(lines)]
                    entry["ranges"].append({"spec": spec, "start": start, "end": end, "valid": 1 <= start <= end <= len(lines), "head": head, "tail": tail})
        files[rel] = entry
    snapshot = {
        "schema": "anchor_snapshot/v1",
        "note": "参考项目只读快照：记录所引文件的 SHA-256、行号范围与首行摘录；正文引用前缀 REF:。",
        "files": files,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    invalid = [rel for rel, e in files.items() if not e["exists"] or any(not r["valid"] for r in e["ranges"])]
    print(json.dumps({"files": len(files), "ranges": sum(len(e["ranges"]) for e in files.values()), "invalid": invalid[:20], "invalid_count": len(invalid)}, ensure_ascii=False))


if __name__ == "__main__":
    main()