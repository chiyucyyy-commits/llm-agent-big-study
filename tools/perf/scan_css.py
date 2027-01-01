import json
import re
from pathlib import Path

css = Path(__file__).resolve().parents[2] / "tools/index_template/style.css".read_text(encoding="utf-8")
print("css chars:", len(css))
for pat in [r":has\(", r"backdrop-filter", r"filter\s*:", r"@keyframes", r"animation\s*:", r"transition\s*:", r"\*\s*\{", r"content-visibility", r"position\s*:\s*sticky", r"will-change", r"box-shadow", r"!important"]:
    print("%-22s %d" % (pat, len(re.findall(pat, css))))
print("rules approx:", css.count("{"))
print("topbar backdrop in body.html:", "backdrop" in Path(__file__).resolve().parents[2] / "tools/index_template/body.html".read_text(encoding="utf-8"))
