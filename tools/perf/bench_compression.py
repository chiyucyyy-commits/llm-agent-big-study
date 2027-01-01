import os
import tempfile
import gzip
import json
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[2]
out = {}
for name in ["index.html", "workbench.html", "studio/templates/hub.html", "studio/templates/station.html",
             "studio/static/style.css", "studio/static/station.js", "studio/static/graph_core.js"]:
    b = (root / name).read_bytes()
    gz = gzip.compress(b, compresslevel=6)
    out[name] = {"raw": len(b), "gzip6": len(gz), "ratio": round(len(gz) / len(b), 3)}
    print(name, out[name])

try:
    req = urllib.request.Request("https://chiyucyyy-commits.github.io/llm-agent-big-study/index.html", method="HEAD",
                                 headers={"Accept-Encoding": "gzip, br", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        print("live headers:", r.status, {k: v for k, v in r.headers.items() if k.lower() in ("content-length", "content-encoding", "cache-control", "etag", "last-modified", "server", "expires", "vary")})
        out["live_index_headers"] = dict(r.headers)
except Exception as e:
    print("live fetch failed:", type(e).__name__, str(e)[:200])
    out["live_error"] = str(e)[:300]

(OUT / "compression.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
