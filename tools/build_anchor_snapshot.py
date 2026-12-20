import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = Path(r"<local-work>\Project Library\参考项目")
OUT = ROOT / "evidence" / "reference-project_anchor_snapshot.json"
PATTERN = re.compile(r"JC:([A-Za-z0-9_\-./]+?\.(?:py|md)):([0-9,\-]+)")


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


def git_status(rel):
    proc = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", rel], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.stdout.strip()


def main():
    refs = {}
    for path in list(ROOT.rglob("*.md")) + list(ROOT.rglob("*.json")):
        if path == OUT or "gates" in path.parts and "bundle" in path.name:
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
                "git_status": git_status(rel),
            })
            for spec in sorted(refs[rel]):
                for start, end in parse_specs(spec):
                    head = [lines[i - 1].strip()[:160] for i in range(start, min(start + 2, end + 1)) if 1 <= i <= len(lines)]
                    tail = [lines[i - 1].strip()[:160] for i in range(max(start, end - 1), end + 1) if 1 <= i <= len(lines)]
                    entry["ranges"].append({"spec": spec, "start": start, "end": end, "valid": 1 <= start <= end <= len(lines), "head": head, "tail": tail})
        files[rel] = entry
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.splitlines()
    snapshot = {
        "captured_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
        "repo": str(REPO),
        "head": head,
        "dirty_entries": len(dirty),
        "note": "参考项目 工作区存在并行未提交改动；本快照按抓取时刻的文件内容存 SHA-256 与行号摘录。",
        "files": files,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    invalid = [rel for rel, e in files.items() if not e["exists"] or any(not r["valid"] for r in e["ranges"])]
    print(json.dumps({"files": len(files), "ranges": sum(len(e["ranges"]) for e in files.values()), "invalid": invalid[:20], "invalid_count": len(invalid)}, ensure_ascii=False))


if __name__ == "__main__":
    main()