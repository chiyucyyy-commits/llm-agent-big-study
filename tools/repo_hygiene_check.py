#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
ROOT_MD_ALLOW = {"README.md", "CHANGELOG.md", "AGENTS.md"}
AUDIT_MD_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9-]*\.md$")
TEXT_SUFFIXES = {
    ".md", ".py", ".ps1", ".json", ".jsonl", ".txt", ".yml", ".yaml",
    ".toml", ".html", ".js", ".css", ".csv", ".svg",
}
SKIP_PARTS = {".git", ".ctx", ".venv", "node_modules", "__pycache__"}
TEMP_SUFFIXES = {".tmp", ".bak", ".orig", ".rej"}
SENSITIVE_EXACT = {".env"}
SENSITIVE_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".kdbx"}

SECRET_PATTERNS = [
    ("模型或云平台密钥", re.compile(r"sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}")),
    ("代码托管令牌", re.compile(r"(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})")),
    ("私钥材料", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]
LOCAL_PATTERNS = [
    ("本机绝对路径", re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:(?:[\\/])+(?:Users|项目代码|Python[\\/]+Python\d+)(?:[\\/])")),
    ("微信本机标识", re.compile(r"wxid_[A-Za-z0-9_-]{4,}|xwechat_files", re.I)),
    ("会话数字标识", re.compile(r"会话\s*\d{12,}|conversation[_ -]?id[\"'\s]*[:=]\s*[\"']?\d{12,}", re.I)),
    ("真实姓名或本机用户名", re.compile("\u66f9\u6587\u5b89|Cao" " Wenan|\u6c60\u9c7c(?!cy)")),
    ("个人常用邮箱", re.compile(r"[A-Za-z0-9._%+-]+(?:@qq\.com|@163\.com|@126\.com)", re.I)),
]
CODENAME_RE = re.compile("Job" + "Compass|job" + "compass|\u804c\u822a|Spark" + "Trail|spark" + "trail")
CODENAME_ALLOW = {"tools/validate_platform.py", "tools/repo_hygiene_check.py"}
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*(<[^>]+>|[^)\s]+)(?:\s+[^)]*)?\)")
TOKEN_RE = re.compile(r"`([^`\n]+)`")
PATH_PREFIXES = ("docs/", ".github/", "tools/", "prompt_lab/", "stations/", "eval/", "data/", "evidence/", "research/", "assets/")
TOKEN_EXTS = (".md", ".py", ".json", ".ps1", ".yml", ".yaml", ".txt")


def candidate_files(root):
    root = Path(root)
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True, check=False)
    top_ok = top.returncode == 0 and Path(top.stdout.decode("utf-8").strip()).resolve() == root.resolve()
    if top_ok:
        proc = subprocess.run(
            ["git", "-c", "core.quotepath=false", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            cwd=root, capture_output=True, check=False,
        )
        if proc.returncode == 0:
            rels = [x.decode("utf-8") for x in proc.stdout.split(b"\0") if x]
            return sorted({r for r in rels if (root / r).is_file()})
    out = []
    for p in root.rglob("*"):
        if p.is_file() and not (SKIP_PARTS & set(p.relative_to(root).parts)):
            out.append(p.relative_to(root).as_posix())
    return sorted(out)


REQUIRED_ASSETS = ("workbench.html", "studio/build_workbench.py", "studio/app.py")


def audit(root, rels, check_assets=False):
    root = Path(root)
    errors = []
    links_checked = 0
    for rel in rels:
        p = root / rel
        parts = set(Path(rel).parts)
        if parts & SKIP_PARTS:
            errors.append(f"本地或虚拟环境目录进入仓库: {rel}")
            continue
        posix = Path(rel).as_posix()
        name = p.name
        if "/" not in posix and posix.endswith(".md") and posix not in ROOT_MD_ALLOW:
            errors.append(f"根目录 Markdown 白名单外文件: {posix}（应移入 docs/ 或对应模块目录）")
        if posix.startswith("docs/audits/") and "/" not in posix[len("docs/audits/"):] and posix.endswith(".md"):
            if not AUDIT_MD_RE.match(name):
                errors.append(f"审计报告命名应为 YYYY-MM-DD-英文小写短横线.md: {posix}")
        if p.suffix.lower() in TEMP_SUFFIXES:
            errors.append(f"临时或合并残留文件: {posix}")
        low_name = name.lower()
        is_env_example = low_name in {".env.example", ".env.sample", ".env.template"}
        if (low_name in SENSITIVE_EXACT or (low_name.startswith(".env.") and not is_env_example)) or p.suffix.lower() in SENSITIVE_SUFFIXES:
            errors.append(f"敏感配置文件类型禁止入库: {posix}")
        if re.search(r"(?i)(wechat_filehelper|xwechat|聊天记录导出|chat_export|^cookies?\.(json|txt)$|^credentials?\.(json|txt)$)", name):
            errors.append(f"疑似聊天或凭证原始导出文件: {posix}")

        if p.suffix.lower() not in TEXT_SUFFIXES or p.stat().st_size > 5_000_000:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if posix != "tools/repo_hygiene_check.py":
            for label, pat in SECRET_PATTERNS + ([] if posix == "tools/validate_platform.py" else LOCAL_PATTERNS):
                m = pat.search(text)
                if m:
                    line_no = text.count("\n", 0, m.start()) + 1
                    errors.append(f"{label}命中: {posix}:{line_no}")
            if posix not in CODENAME_ALLOW and CODENAME_RE.search(text):
                m = CODENAME_RE.search(text)
                line_no = text.count("\n", 0, m.start()) + 1
                errors.append(f"内部项目专名命中: {posix}:{line_no}")

        if posix.endswith(".md"):
            clean = re.sub(r"```.*?```", "", text, flags=re.S)
            for m in LINK_RE.finditer(clean):
                target = m.group(1).strip("<>")
                if target.startswith(("http://", "https://", "mailto:", "tel:", "data:", "#", "//")) or "{{" in target:
                    continue
                target_path, _, _ = target.partition("#")
                if not target_path:
                    continue
                links_checked += 1
                if not (p.parent / unquote(target_path)).exists():
                    errors.append(f"失效相对链接: {posix} -> {target}")

    for doc in ("README.md", "docs/README.md", "prompt_lab/README.md", ".github/CONTRIBUTING.md"):
        p = root / doc
        if not p.exists():
            continue
        text = re.sub(r"```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)
        for m in TOKEN_RE.finditer(text):
            token = m.group(1).strip()
            if token.startswith(PATH_PREFIXES) and token.endswith(TOKEN_EXTS) and not re.search(r"[<>{}\*\s]", token):
                if not (root / token).exists():
                    errors.append(f"文档中的仓库路径不存在: {doc} -> {token}")

    if check_assets:
        for must in REQUIRED_ASSETS:
            if must not in rels:
                errors.append(f"必需构建资产缺失: {must}")

    return {
        "ok": not errors,
        "files_checked": len(rels),
        "relative_links_checked": links_checked,
        "workbench_assets": list(REQUIRED_ASSETS) if check_assets else [],
        "error_count": len(errors),
        "errors": errors[:100],
    }


def selftest():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        bad = {
            "README.md": "# ok\n[broken](./missing.md)\n",
            "stray.md": "x",
            "docs/bad.md": "C" + ":\\Users\\someone\\secret\n",
            "docs/wx.md": "wxid_" + "test12345\n",
            "docs/session.md": "会话 " + "3811841630555" + "650\n",
            "docs/key.txt": "ghp_" + "A" * 32,
            ".env.local": "TOKEN=x",
            "docs/audits/审计报告.md": "x",
        }
        for rel, content in bad.items():
            p = root / rel.strip()
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
        rels = [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]
        res = audit(root, rels)
        required = ("根目录 Markdown", "本机绝对路径", "微信本机标识", "会话数字标识", "代码托管令牌", "敏感配置", "失效相对链接", "审计报告命名")
        joined = "\n".join(res["errors"])
        if res["ok"] or any(label not in joined for label in required):
            raise SystemExit(json.dumps({"selftest": "failed", "missing_labels": [x for x in required if x not in joined], "result": res}, ensure_ascii=False))
        (root / " stray.md").unlink(missing_ok=True)
        (root / "stray.md").unlink(missing_ok=True)
        for rel in bad:
            (root / rel.strip()).unlink(missing_ok=True)
        (root / "docs/audits").mkdir(parents=True, exist_ok=True)
        (root / "README.md").write_text("# ok\n[guide](./docs/guide.md)\n", encoding="utf-8")
        (root / "docs/guide.md").write_text("# guide\n", encoding="utf-8")
        (root / "docs/audits/2026-12-22-repo-check.md").write_text("# audit\n", encoding="utf-8")
        rels = ["README.md", "docs/guide.md", "docs/audits/2026-12-22-repo-check.md"]
        good = audit(root, rels)
        if not good["ok"]:
            raise SystemExit(json.dumps({"selftest": "failed_clean_fixture", "result": good}, ensure_ascii=False))
        outer = root / "outer_git"
        inner = outer / "nested"
        (inner / "tools").mkdir(parents=True)
        (outer / ".gitignore").write_text("nested/\n", encoding="utf-8")
        (inner / "README.md").write_text("# nested\n", encoding="utf-8")
        (inner / "tools" / "a.py").write_text("print(1)\n", encoding="utf-8")
        init = subprocess.run(["git", "init", "-q"], cwd=outer, capture_output=True, check=False)
        nested_rels = candidate_files(inner)
        if init.returncode != 0 or "README.md" not in nested_rels or "tools/a.py" not in nested_rels:
            raise SystemExit(json.dumps({"selftest": "failed_nested_git_fallback", "rels": nested_rels}, ensure_ascii=False))
    print(json.dumps({"selftest": "ok", "caught_error_count_min": 8}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    result = audit(ROOT, candidate_files(ROOT), check_assets=True)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
