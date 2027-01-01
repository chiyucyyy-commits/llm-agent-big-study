import re
from pathlib import Path

root = Path(__file__).resolve().parents[2]

for name in ["index.html", "workbench.html"]:
    f = root / name
    s = f.read_text(encoding="utf-8")
    print("==", name, "chars", len(s), "bytes", f.stat().st_size)
    print("scripts:", len(re.findall(r"<script", s)), "styles:", len(re.findall(r"<style", s)))
    for m in re.finditer(r"<script([^>]*)>", s):
        print("  script attrs:", m.group(1)[:120])
    for i, m in enumerate(re.finditer(r"<script[^>]*>(.*?)</script>", s, re.S)):
        body = m.group(1)
        print("   script[%d] len %d head: %s" % (i, len(body), body[:90].replace("\n", " ")))
    for i, m in enumerate(re.finditer(r"<style[^>]*>(.*?)</style>", s, re.S)):
        print("   style[%d] len %d" % (i, len(m.group(1))))
    urls = re.findall(r'(?:src|href)="(https?://[^"]+)"', s)
    print("external refs:", len(urls), urls[:12])
    imgs = re.findall(r'<img[^>]*>', s)
    print("img tags:", len(imgs))
    data_imgs = [i for i in imgs if "data:image" in i]
    print("data-uri imgs:", len(data_imgs), "approx chars:", sum(len(i) for i in data_imgs))
    print("inline handlers onclick:", len(re.findall(r'onclick=', s)))
    print("fetch/api refs:", len(re.findall(r'fetch\(', s)))
