import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True, exist_ok=True)


def sh(*args):
    p = subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.stdout


now = datetime.now().astimezone().isoformat(timespec="seconds")
head = sh("rev-parse", "HEAD").strip()
subject = sh("log", "-1", "--format=%s").strip()
porcelain = [line for line in sh("status", "--porcelain").splitlines() if line.strip()]
modified = [line[3:] for line in porcelain if line[:2].strip() and not line.startswith("??")]
untracked = [line[3:] for line in porcelain if line.startswith("??")]

changed_files = []
for rel in modified[:200]:
    p = ROOT / rel
    if p.is_file():
        changed_files.append({"path": rel, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()[:16], "mtime": datetime.fromtimestamp(p.stat().st_mtime).astimezone().isoformat(timespec="seconds")})

snapshot = {
    "snapshot_time": now,
    "head": head,
    "head_subject": subject,
    "porcelain_count": len(porcelain),
    "modified_count": len(modified),
    "untracked_count": len(untracked),
    "modified": modified,
    "untracked": untracked,
    "modified_file_hashes": changed_files,
}
(OUT / "18_worktree_snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")

html = (ROOT / "index.html").read_text(encoding="utf-8")
scripts_src = re.findall(r"<script[^>]*\bsrc\s*=\s*[\"']([^\"']+)[\"']", html)
links = re.findall(r"<link[^>]*\bhref\s*=\s*[\"']([^\"']+)[\"']", html)
imgs = re.findall(r"<img[^>]*\bsrc\s*=\s*[\"']([^\"']+)[\"']", html)
external_script = [s for s in scripts_src if s.startswith(("http://", "https://", "//"))]
external_link = [s for s in links if s.startswith(("http://", "https://", "//"))]
inline_script_blocks = len(re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html))
doc_lib = re.search(r"const DOC_LIB = (\[.*?\]);\n", html, re.S)
station_lib = re.search(r"const STATION_LIB = (\[.*?\]);\n", html, re.S)
stat = {
    "snapshot_time": now,
    "index_chars": len(html),
    "script_src": scripts_src,
    "external_script": external_script,
    "link_href": links[:20],
    "external_link": external_link,
    "img_src_sample": imgs[:10],
    "inline_script_blocks": inline_script_blocks,
    "has_doc_lib": bool(doc_lib),
    "has_station_lib": bool(station_lib),
    "has_placeholder": ("__DOCS__" in html) or ("__DOC_LIB__" in html),
    "doc_groups": len(json.loads(doc_lib.group(1))) if doc_lib else 0,
    "station_groups": len(json.loads(station_lib.group(1))) if station_lib else 0,
}
if doc_lib:
    groups = json.loads(doc_lib.group(1))
    stat["doc_count"] = len({it["p"] for g in groups for it in g["items"]})
if station_lib:
    sgroups = json.loads(station_lib.group(1))
    stat["station_docs"] = len({d["p"] for sg in sgroups for st in sg["stations"] for d in st["docs"]})
(OUT / "19_index_static_check.json").write_text(json.dumps(stat, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"snapshot": {k: snapshot[k] for k in ("snapshot_time", "head", "porcelain_count", "modified_count", "untracked_count")}, "index": stat}, ensure_ascii=False)[:900])
