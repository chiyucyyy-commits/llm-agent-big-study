import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "eval"


def render(data):
    lines = [
        f"# {data['title']}",
        "",
        f"版本：{data['version']}｜建议用时：{data['time_limit_min']} 分钟",
        "",
        data["instructions"],
        "",
        "## 单选题（每题 2 分，共 40 分）",
        "",
    ]
    for item in data["items"]:
        if item["type"] != "single":
            continue
        veto = "〔否决项〕" if item.get("veto") else ""
        lines.append(f"### {item['id']}（第 {item['station']} 站）{veto}")
        lines.append("")
        lines.append(item["prompt"])
        lines.append("")
        for key in sorted(item["options"]):
            lines.append(f"- {key}. {item['options'][key]}")
        lines.append("")
    lines.append("## 情景题（每题 30 分，共 60 分）")
    lines.append("")
    for item in data["items"]:
        if item["type"] != "scenario":
            continue
        lines.append(f"### {item['id']}（第 {item['station']} 站）")
        lines.append("")
        lines.append(item["prompt"])
        lines.append("")
        lines.append("评分观察点：")
        lines.append("")
        for c in item["criteria"]:
            lines.append(f"- {c['id']}（{c['points']} 分）：{c['text']}")
        lines.append("")
    lines.extend([
        "## 提交方式",
        "",
        "把单选答案与情景题分项自评/评审分写入 `eval/answer_sheet.example.json` 同结构的文件，然后运行：",
        "",
        "```powershell",
        "python -X utf8 tools/score_test.py eval/" + ("pre_test.json" if data["test"] == "pre" else "post_test.json") + " eval/answer_sheet.example.json --manual eval/manual_scores.example.json",
        "```",
        "",
        "单选答案与解析在 `eval/answer_key.json`；做完前不要翻。",
        "",
        "---",
        "",
        "作者：池鱼cy · 让AI更会用AI",
        "",
    ])
    return "\n".join(lines)


def main():
    for name in ("pre", "post"):
        data = json.loads((EVAL / f"{name}_test.json").read_text(encoding="utf-8"))
        out = EVAL / f"{name}_test.md"
        out.write_text(render(data), encoding="utf-8")
        print(out.name, len(out.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()