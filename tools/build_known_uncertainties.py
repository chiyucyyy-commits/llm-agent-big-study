from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
REPO = Path(r"<local-work>\Project Library\参考项目")
OUT = ROOT / "known_uncertainties.md"
CONFIG = [
    ("R01", "调研_阿里系58篇总纲_2026-12-09.md", [(9, 53), (977, 986)]),
    ("R02", "调研_阿里技术6篇Loop与Harness及Agent评测拆解_2026-12-09.md", [(390, 447), (1043, 1107)]),
    ("R03", "调研_阿里技术14篇Harness工程与验证体系拆解_2026-12-09.md", [(792, 850)]),
    ("R04", "调研_阿里技术10篇知识工程与技能评测拆解_2026-12-09.md", [(794, 848)]),
    ("R05", "调研_阿里技术16篇AI-Native工程实践拆解与参考项目映射_2026-12-09.md", [(665, 672)]),
    ("R06", "调研_知识库与评测基准三篇拆解_2026-12-11.md", [(173, 184), (283, 293), (331, 340), (590, 593)]),
    ("R07", "调研_四篇大厂文章拆解与参考项目映射_2026-12-11.md", [(417, 430), (647, 650)]),
    ("R08", "调研_国外大厂与GitHub热门项目及Skill生态_2026-12-12.md", [(325, 333)]),
    ("R09", "调研_MiniMax_Code_Harness三阶效率拆解与参考项目映射_2026-12-13.md", [(374, 381)]),
    ("R10", "调研_GPT-6.3Astra_路线转向与项目落地_2026-12-13.md", [(641, 648)]),
    ("R11", "微信文章调研_大模型百万上下文_对参考项目的可吸收点_2026-12-02.md", [(90, 97), (170, 181), (212, 224)]),
    ("R12", "智能体技能图谱_2026-10-28.md", [(6, 23)]),
    ("R13", "主动式Agent经验层调研_2026-10-28.md", [(112, 127), (143, 161)]),
    ("R14", "research/大厂文章十一篇_深度拆解与参考项目落地_2026-12-18.md", [(623, 636)]),
    ("R15", "research/美团技术团队_2026H2_13篇拆解与参考项目落地_2026-12-09.md", [(533, 539)]),
    ("R16", "research/GitHub技能插件生态_深度拆解与参考项目落地_2026-12-18.md", [(410, 419)]),
]


def main():
    lines = [
        "# 已知不确定（调研原文继承）",
        "",
        "生成日期：2026-12-20｜生成器：`tools/build_known_uncertainties.py`",
        "",
        "规则：以下内容逐字摘自 参考项目 指定调研文档的「边界与未核实 / 诚实边界 / 未确证项 / 本卷没有解决的问题」等段落，只加引用前缀，不改写、不删减。平台讲义引用这些调研文档时，必须连同对应边界一起继承；若与一手来源冲突，以一手来源为准并在讲义标出分歧。",
        "",
        "> 说明：R13 没有单列边界标题，这里继承其“独立判断（与作者分歧）”与“待裁决”两节；R11 继承“作者的反思”“明确不建议吸收的内容”“验证与残留风险”三节。",
        "",
    ]
    for rid, rel, ranges in CONFIG:
        path = REPO / "docs" / rel
        src = path.read_text(encoding="utf-8").splitlines()
        spec = []
        block = []
        for start, end in ranges:
            chunk = src[start - 1:end]
            spec.append(f"L{start}-{end}")
            block.extend(chunk)
            block.append("")
        lines.append(f"## {rid}")
        lines.append("")
        lines.append(f"来源：`JC:docs/{rel}`（{'；'.join(spec)}）")
        lines.append("")
        for line in block:
            if line.strip():
                lines.append("> " + line)
            else:
                lines.append(">")
        if lines[-1] == ">":
            lines.pop()
        lines.append("")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(OUT), "chars": len(OUT.read_text(encoding="utf-8")), "sections": len(CONFIG)}, ensure_ascii=False))


if __name__ == "__main__":
    main()