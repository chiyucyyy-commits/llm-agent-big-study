"""公开站点去路径门禁：检查构建产物 index.html 内嵌的文档、概念节点与十站数据。

规则：
- 围栏代码块、链接目标、HTML 属性与 URL 不检查；
- 内联代码若是命令（python/pip/npm/git 等开头）不检查，其余按正文检查；
- 命中任一本仓库真实存在的文件名，或命中本仓库目录前缀，即判失败；
- 通用约定文件名（如 AGENTS.md）不算内部路径；
- 外部来源项目的文件名（如 smolagents 的 agents.py）与本仓库文件不重名，允许出现。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {".git", ".ctx", ".venv", "__pycache__", "node_modules"}
ALLOW_DIR = {"tools/resources/prompts"}
GENERIC_NAMES = {"AGENTS.md"}
INTERNAL_PREFIX = re.compile(
    r"(?<![A-Za-z0-9_./-])(?:stations|prompt_lab|evidence|eval|tools|research|data|docs|skills_hub|assets)/[A-Za-z0-9_./<>{}\u4e00-\u9fff|-]*"
)
FILE_RE = re.compile(r"[A-Za-z0-9_\u4e00-\u9fff.-]+\.(?:md|py|json|ps1|txt|lock|yaml|yml|toml|js|ts|vue|css|html)\b")
FENCE_RE = re.compile(r"```.*?```", re.S)
LINK_RE = re.compile(r"\]\([^)\s]+\)|(?:href|src)=\"[^\"]*\"|https?://[^\s)\]>\"']+")
CODE_RE = re.compile(r"`([^`\n]+)`")
CMD_RE = re.compile(r"^\s*(?:python3?|pip3?|npm|npx|git|cd|node|pwsh|powershell|bash|sh|curl|set|export|\.\\)(?:\s|$)")


def repo_names():
    names = set()
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if set(p.relative_to(ROOT).parts) & SKIP_PARTS:
            continue
        names.add(p.name)
    return names


def clean(text):
    text = FENCE_RE.sub(" ", text)
    text = LINK_RE.sub(" ", text)
    text = CODE_RE.sub(lambda m: " " if CMD_RE.match(m.group(1)) else " " + m.group(1) + " ", text)
    return text


def hits(text, names):
    found = []
    for m in FILE_RE.finditer(text):
        if m.group(0) in names and m.group(0) not in GENERIC_NAMES:
            found.append(m.group(0))
    for m in INTERNAL_PREFIX.finditer(text):
        if m.group(0) not in ALLOW_DIR:
            found.append(m.group(0))
    return found


def extract(html, var, pattern):
    m = re.search(pattern, html)
    if not m:
        raise SystemExit(f"public_paths_check: index.html 中找不到 {var}")
    return json.loads(m.group(1))


def main():
    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")
    docs = extract(html, "DOCS", r"const DOCS = (\{.*?\});\n")
    nodes = extract(html, "NODES", r"const NODES = (\[.*?\]);\n")
    stations = extract(html, "STATIONS", r"const STATIONS = (\[.*?\]);\n")
    prompts = extract(html, "PROMPTS", r"const PROMPTS = (\[.*?\]);\n")
    meta_fields = ("source", "task", "scope", "title", "tags", "risk", "category", "kind")
    names = repo_names()
    problems = []
    def scan(text, where):
        for h in hits(clean(text), names):
            problems.append(f"{where}: {h}")
    for rel, body in docs.items():
        scan(body, rel)
    for n in nodes:
        scan(json.dumps(n, ensure_ascii=False), f"节点 {n.get('id')}")
    for s in stations:
        scan(json.dumps(s, ensure_ascii=False), f"第 {s.get('num')} 站")
    for p in prompts:
        for k in meta_fields:
            v = p.get(k)
            for s in (v if isinstance(v, list) else [v]):
                if isinstance(s, str):
                    scan(s, f"提示词 {p.get('id')}.{k}")
    if problems:
        print(f"公开站点去路径门禁失败：{len(problems)} 处")
        for p in problems:
            print(" -", p)
        return 1
    print(f"公开站点去路径门禁通过：{len(docs)} 篇文档、{len(nodes)} 个节点、{len(stations)} 站、{len(prompts)} 条提示词元信息均未出现内部文件名或目录。")
    return 0


if __name__ == "__main__":
    sys.exit(main())