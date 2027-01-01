import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
s = (ROOT / "index.html").read_text(encoding="utf-8")
print("== index.html inline data block sizes (chars) ==")
for name in ["STATIONS", "NODES", "RELATIONS", "PROMPTS", "PROMPT_TAXONOMY", "LEARNING_MAP", "FLASHCARDS", "DOC_LIB", "STATION_LIB", "DOCS"]:
    m = re.search(r"const %s = (.*?);\n" % name, s)
    if m:
        print("%-16s %d" % (name, len(m.group(1))))
    else:
        print("%-16s not found" % name)

wb = (ROOT / "workbench.html").read_text(encoding="utf-8")
m = re.search(r"const ARCHS = (\{.*?\});\n", wb)
print("\nworkbench ARCHS chars:", len(m.group(1)) if m else "not found")

sys.path.insert(0, str(ROOT / "studio"))
t0 = time.perf_counter()
import app as studio_app  # noqa: E402
t1 = time.perf_counter()
print("\nstudio app import time (21 data modules): %.2f s" % (t1 - t0))
print("ARCHS json chars:", len(json.dumps(studio_app.ARCHS, ensure_ascii=False)))
