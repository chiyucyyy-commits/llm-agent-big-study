import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / ".ctx" / "backup_tags_pruned.json"


def run(args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout


def list_tags():
    fmt = "%(refname:short)\t%(creatordate:iso-strict)\t%(objectname)"
    rows = []
    for line in run(["for-each-ref", f"--format={fmt}", "refs/tags"]).splitlines():
        parts = line.split("\t")
        if len(parts) == 3:
            rows.append({"name": parts[0], "date": parts[1], "sha": parts[2]})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--keep-extra", type=int, default=10)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--now", default="")
    args = ap.parse_args()
    now = datetime.fromisoformat(args.now) if args.now else datetime.now(timezone.utc).astimezone()
    cutoff = now - timedelta(days=args.days)
    tags = list_tags()
    backups = []
    others = []
    for t in tags:
        dt = datetime.fromisoformat(t["date"])
        t["dt"] = dt
        (backups if t["name"].startswith("backup-") else others).append(t)
    old = sorted([t for t in backups if t["dt"] < cutoff], key=lambda t: t["dt"])
    recent = [t for t in backups if t["dt"] >= cutoff]
    limit = len(others) + args.keep_extra
    excess = max(0, len(tags) - limit)
    delete = old[:excess] if excess else []
    report = {
        "now": now.isoformat(),
        "cutoff": cutoff.isoformat(),
        "total_before": len(tags),
        "non_backup": len(others),
        "backup_total": len(backups),
        "backup_old": len(old),
        "backup_recent": len(recent),
        "limit": limit,
        "excess": excess,
        "delete": [{"name": t["name"], "sha": t["sha"], "date": t["date"]} for t in delete],
        "keep_backup": [t["name"] for t in recent],
        "applied": False,
    }
    if args.apply and delete:
        for t in delete:
            run(["tag", "-d", t["name"]])
        after = list_tags()
        report["total_after"] = len(after)
        report["applied"] = True
        ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
        prev = json.loads(ARCHIVE.read_text(encoding="utf-8")) if ARCHIVE.exists() else []
        prev.append({"pruned_at": now.isoformat(), "deleted": report["delete"], "total_before": report["total_before"], "total_after": len(after)})
        ARCHIVE.write_text(json.dumps(prev, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))
    if args.apply:
        return 0 if report.get("total_after", 0) <= limit else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
