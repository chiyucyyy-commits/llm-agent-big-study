import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLOCK = re.compile(r"<!--\s*volatile:start\s+(.*?)-->(.*?)<!--\s*volatile:end\s*-->", re.S)
ATTR = re.compile(r'(\w+)="([^"]*)"')


def collect(paths):
    items = []
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for m in BLOCK.finditer(text):
            attrs = dict(ATTR.findall(m.group(1)))
            start_line = text[:m.start()].count("\n") + 1
            items.append({
                "file": str(path.relative_to(ROOT)).replace("\\", "/"),
                "line": start_line,
                "id": attrs.get("id", ""),
                "anchor": attrs.get("anchor", ""),
                "text": m.group(2).strip(),
            })
    return items


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    targets = [Path(p) for p in args.paths] if args.paths else sorted(
        p for p in ROOT.rglob("*.md") if not {".venv", ".git", ".ctx", ".github"} & set(p.parts)
    )
    items = collect(targets)
    if args.json:
        print(json.dumps(items, ensure_ascii=False, indent=2))
        return
    for item in items:
        print(f"[{item['id']}] {item['file']}:{item['line']} | {item['anchor']}")
        print(item["text"])
        print()


if __name__ == "__main__":
    main()