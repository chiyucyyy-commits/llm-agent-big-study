"""公开站点的展示层：把内部文件路径、参考项目行号引用换成读者能读懂的名称。

只作用于嵌入 index.html 的展示副本；仓库里的 Markdown 原件不动。
"""
import re

REF_MODULES = {
    "ai/orchestrator.py": "调度编排",
    "ai/prompts.py": "提示词模块",
    "ai/client.py": "模型客户端",
    "ai/hooks.py": "钩子与重试",
    "ai/memory_candidates.py": "记忆候选",
    "ai/memory.py": "记忆",
    "ai/context.py": "上下文装配",
    "ai/context_segments.py": "上下文分段",
    "ai/pricing.py": "计费",
    "ai/personas.py": "角色定义",
    "ai/tool_audit.py": "工具审计",
    "ai/llm_errors.py": "模型错误分类",
    "ai/audit.py": "指令面审计",
    "ai/routing.py": "模型路由",
    "ai/reasoning.py": "推理档位",
    "ai/model_registry.py": "模型目录",
    "ai/plans.py": "执行计划",
    "ai/fallback.py": "降级链路",
    "ai/budget.py": "预算控制",
    "rag/retriever.py": "混合检索器",
    "rag/bm25.py": "BM25 检索",
    "rag/sources.py": "来源分层",
    "rag/preprocess.py": "检索预处理",
    "rag/service.py": "检索服务",
    "rag/store.py": "检索存储",
    "matcher/calibration.py": "匹配校准",
    "matcher/chance_baseline.py": "随机基线",
    "matcher/evaluation.py": "匹配评测",
    "matcher/stacked_scorer.py": "堆叠评分",
    "matcher/weights.py": "匹配权重",
    "matcher/gate_state.py": "闸门状态",
    "kernel/bus.py": "内核总线",
    "kernel/lifecycle.py": "生命周期",
    "kernel/registry.py": "内核注册表",
    "kernel/presets.py": "内核预设",
    "reference_mcp/tool_specs.py": "MCP 工具规格",
    "scripts/instruction_sop.py": "指令面治理脚本",
    "scripts/system_probe.py": "系统探针",
    "scripts/skillctl.py": "技能管理脚本",
    "scripts/rca.py": "根因归因脚本",
    "scripts/attribution.py": "归因脚本",
    "scripts/run_ledger.py": "运行台账脚本",
    "scripts/claim.py": "声明校验脚本",
    "scripts/verify/architecture-guards.mjs": "架构守卫",
    "webapp/qa_engine.py": "问答引擎",
    "webapp/qa_tools.py": "问答工具",
    "webapp/ai_cache.py": "模型响应缓存",
    "frontend/package.json": "前端依赖清单",
    "bohrium/LLM检索提示词.md": "调研《LLM 检索提示词》",
    "docs/eval/ui_rubric.md": "调研《界面评审 rubric》",
    "docs/eval/quality_vision.md": "调研《质量愿景》",
    "docs/tool-design.md": "调研《工具设计》",
    "docs/tasks/AU-101.md": "调研《任务 AU-101》",
    "docs/智能体技能图谱.md": "《智能体技能图谱》",
    "docs/主动式Agent经验层调研.md": "调研《主动式 Agent 经验层》",
    "docs/experiments/语义引擎切换对比.md": "实验《语义引擎切换对比》",
    "docs/context_audit/SOP_指令面治理.md": "调研《SOP：指令面治理》",
    "docs/reviews/任务级评测基线_冻结与回归对账.md": "调研《任务级评测基线：冻结与回归对账》",
    "docs/reviews/证据强度台账.md": "调研《证据强度台账》",
    "docs/reviews/授权闸fail_closed评审.md": "调研《授权闸 fail-closed 评审》",
    "docs/reviews/改写返工与上下文熵增共同根因审计.md": "调研《改写返工与上下文熵增共同根因审计》",
    "docs/reviews/语义相似度反向_文献与竞品调研.md": "调研《语义相似度反向：文献与竞品调研》",
    "docs/reviews/返工回滚共同根因复盘.md": "调研《返工回滚共同根因复盘》",
    "docs/reviews/rca_*.md": "调研《RCA 复盘》",
    "docs/调研_阿里系58篇总纲.md": "调研《阿里系 58 篇总纲》",
    "docs/调研_阿里技术6篇Loop与Harness及Agent评测拆解.md": "调研《阿里技术 6 篇：Loop、Harness 与 Agent 评测拆解》",
    "docs/调研_阿里技术14篇Harness工程与验证体系拆解.md": "调研《阿里技术 14 篇：Harness 工程与验证体系拆解》",
    "docs/调研_阿里技术10篇知识工程与技能评测拆解.md": "调研《阿里技术 10 篇：知识工程与技能评测拆解》",
    "docs/调研_阿里技术16篇AI-Native工程实践拆解与参考项目映射.md": "调研《阿里技术 16 篇：AI-Native 工程实践拆解与映射》",
    "docs/调研_知识库与评测基准三篇拆解.md": "调研《知识库与评测基准三篇拆解》",
    "docs/调研_四篇大厂文章拆解与参考项目映射.md": "调研《四篇大厂文章拆解与映射》",
    "docs/调研_国外大厂与GitHub热门项目及Skill生态.md": "调研《国外大厂与 GitHub 热门项目及 Skill 生态》",
    "docs/调研_MiniMax_Code_Harness三阶效率拆解与参考项目映射.md": "调研《MiniMax Code Harness 三阶效率拆解与映射》",
    "docs/调研_GPT-6.3Astra_路线转向与项目落地.md": "调研《GPT-6.3 Astra：路线转向与项目落地》",
    "docs/公众号文章调研_大模型百万上下文_对参考项目的可吸收点.md": "调研《大模型百万上下文：可吸收点》",
    "docs/research/大厂文章十一篇_深度拆解与参考项目落地.md": "调研《大厂文章十一篇：深度拆解与落地》",
    "docs/research/美团技术团队_13篇拆解与参考项目落地.md": "调研《美团技术团队 13 篇拆解与落地》",
    "docs/research/GitHub技能插件生态_深度拆解与参考项目落地.md": "调研《GitHub 技能插件生态：深度拆解与落地》",
    "docs/archive/thesis_instruction_audit/docs/论文/论文语言规范_外部写作提示词综合与裁决.md": "调研《论文语言规范：外部写作提示词综合与裁决》",
    "probe_reference_details.json": "参考项目探针明细",
    "ERRORS.md": "参考项目错误记录",
    "CLAUDE.md": "参考项目 CLAUDE.md 约定",
    "rea_dsh.json": "技能拆解数据",
}

PRIVATE_DIRS = {
    "rag/": "检索模块",
    "docs/": "调研文档",
    "docs/context_audit/": "调研文档",
    "docs/reviews/": "调研文档",
    "docs/research/": "调研文档",
    "docs/research/大厂文章十一篇/": "调研文档",
    "docs/research/github_skill_plugin/": "调研文档",
    "scripts/": "参考项目脚本",
    "reports/": "参考项目报告",
    "reports/ctx_ablation/": "上下文消融报告",
    "reports/ui_rubric_*.json": "界面评审记录",
    "reports/rca_*.json": "RCA 记录",
    "skills_hub/*": "技能库",
    ".qoder/skills/desktop-ui-verify/SKILL.md": "桌面界面验证技能",
    ".qoder/skills": "桌面界面验证技能",
    "src/contracts/": "接口契约",
    "packages/harness": "Harness 包",
    "tests/": "测试",
    "_tmp_research/": "调研临时资料",
    "data/eval/eval_data.json": "评测数据",
    "matcher/": "匹配模块",
    "kernel/": "内核模块",
    "ai/": "核心模块",
    "reference_mcp/": "MCP 工具模块",
    "webapp/": "问答服务",
    "frontend/": "前端",
    "bohrium/": "调研资料",
    "data/eval/": "评测数据",
    "docs/eval/": "调研文档",
    "docs/archive/": "调研文档",
    "docs/tasks/": "调研文档",
    "docs/experiments/": "实验文档",
}

AUX_LABELS = {
    "tools/build_index.py": "首页构建脚本",
    "tools/build_all.py": "全量构建脚本",
    "build_all.py": "全量构建脚本",
    "evidence/build_manifest.json": "构建清单",
    "build_manifest.json": "构建清单",
    "tools/validate_platform.py": "结构校验脚本",
    "tools/audit_agent_surface.py": "指令面审计脚本",
    "tools/personal_paths_check.py": "实证路径校验脚本",
    "tools/personal_ab_tally.py": "A/B 汇总脚本",
    "tools/run_personal_ab.py": "A/B 运行脚本",
    "tools/run_personal_ab_ollama.py": "本地 A/B 运行脚本",
    "tools/intake_check.py": "入库校验脚本",
    "tools/build_repro_runs.py": "复现证据生成脚本",
    "tools/check_links.py": "链接检查脚本",
    "tools/filter_volatile.py": "易变内容筛选脚本",
    "tools/score_test.py": "测验评分脚本",
    "tools/shard_batch.py": "分批脚本",
    "tools/build_v2_crosscheck.py": "交叉核对脚本",
    "tools/ocr_screenshot_intake.py": "截图 OCR 入库脚本",
    "tools/build_anchor_snapshot.py": "锚点快照脚本",
    "tools/build_known_uncertainties.py": "已知不确定生成脚本",
    "tools/local_blind_review.py": "盲评脚本",
    "tools/render_tests.py": "渲染测试脚本",
    "tools/smoke_reader.py": "阅读器冒烟脚本",
    "evidence/smoke_reader_baseline.json": "阅读器冒烟基线",
    "smoke_reader_baseline.json": "阅读器冒烟基线",
    "tools/perf/": "性能基准脚本目录",
    "tools/index_template/": "首页模板",
    "tools/index_template/body.html": "首页模板正文",
    "tools/index_template/app.js": "首页交互脚本",
    "tools/index_template/style.css": "首页样式",
    "tools/": "工具脚本",
    "evidence/repro_runs.json": "复现实跑汇总",
    "evidence/anchor_snapshot.json": "锚点快照",
    "evidence/batch4_links_snapshot.json": "第四批链接快照",
    "evidence/github_repos_snapshot.json": "GitHub 项目快照",
    "evidence/prompt_library_eval.json": "提示词库静态评测报告",
    "evidence/link_recheck.json": "链接复核记录",
    "evidence/link_recheck_round2.json": "链接复核记录（第二轮）",
    "evidence/link_recheck_round3.json": "链接复核记录（第三轮）",
    "evidence/link_reachability.json": "链接可达性记录",
    "evidence/environment.json": "运行环境记录",
    "evidence/framework_runs.json": "框架实跑记录",
    "evidence/agent_surface_report.json": "指令面审计报告",
    "evidence/personal_runs/": "实证路径实跑记录",
    "evidence/personal_runs/artifacts/": "实证路径产物",
    "evidence/personal_runs/artifacts/g9_bfcl/": "G9 BFCL 实跑证据",
    "evidence/personal_runs/artifacts/track_c/": "路径 C 实跑证据",
    "evidence/personal_runs/artifacts/track_b/": "路径 B 实跑产物",
    "evidence/personal_runs/track_a_blackbox_ab.json": "路径 A 黑盒 A/B 记录",
    "evidence/personal_runs/track_a_v2_assertion.json": "路径 A 第二轮断言记录",
    "evidence/personal_runs/track_b_agent_team.json": "路径 B 团队协作记录",
    "evidence/personal_runs/prereg/track_a_blackbox_ab.prereg.json": "路径 A 预注册快照",
    "evidence/personal_runs/prereg/track_a2_second_model.prereg.json": "路径 A 第二模型预注册快照",
    "evidence/personal_runs/prereg/track_a4_fourth_model.prereg.json": "路径 A 第四模型预注册快照",
    "evidence/personal_runs/deepseek_r1_probe.json": "DeepSeek R1 探针记录",
    "evidence/runs/": "复现实跑输出",
    "evidence/": "实证留证目录",
    "data/intake_ledger.json": "材料入库台账",
    "data/roadmap.json": "概念图谱数据",
    "research/geneloop_luoping_1231/": "GeneLoop 与具身智能调研资料",
    "research/agent_surface_and_rea/": "指令面治理调研资料",
    "research/hello_agents/": "hello-agents 拆解资料",
    "research/agent_surface_and_rea/evidence.json": "指令面治理调研证据",
    "research/hello_agents/evidence.json": "hello-agents 拆解证据",
    "prompt_lab/prompts.json": "提示词库数据",
    "prompt_lab/eval_cases.json": "黑盒用例",
    "prompt_lab/eval_cases_v2.json": "黑盒用例（第二轮）",
    "prompt_lab/translations_en.json": "英文版翻译对照",
    "prompt_lab/build_library.py": "提示词库构建脚本",
    "prompt_lab/evaluate_prompts.py": "提示词静态评测脚本",
    "prompt_lab/run_ab.py": "A/B 断言脚本",
    "prompt_lab/run_ab_v2.py": "A/B 断言脚本（第二轮）",
    "prompt_lab/entries_*.py": "提示词条目模块",
    "prompt_lab/slot_labels.py": "字段标签表",
    "prompt_lab/": "提示词库",
    "eval/pre_test.json": "前测题库",
    "eval/post_test.json": "后测题库",
    "eval/answer_key.json": "答案要点",
    "eval/answer_sheet.example.json": "答题卡示例",
    "eval/results/": "测验结果",
    "eval/": "评测资料",
    "repro/": "复现目录",
    "stations/": "各站材料",
    "stations/*/repro/": "各站复现目录",
    "index.html": "首页",
    "app.js": "首页交互脚本",
    "body.html": "首页模板正文",
    "style.css": "首页样式",
    "build_index.py": "首页构建脚本",
    "validate_platform.py": "结构校验脚本",
    "audit_agent_surface.py": "指令面审计脚本",
    "personal_paths_check.py": "实证路径校验脚本",
    "personal_ab_tally.py": "A/B 汇总脚本",
    "run_personal_ab.py": "A/B 运行脚本",
    "run_personal_ab_ollama.py": "本地 A/B 运行脚本",
    "intake_check.py": "入库校验脚本",
    "build_known_uncertainties.py": "已知不确定生成脚本",
    "build_anchor_snapshot.py": "锚点快照脚本",
    "local_blind_review.py": "盲评脚本",
    "render_tests.py": "渲染测试脚本",
    "build_library.py": "提示词库构建脚本",
    "evaluate_prompts.py": "提示词静态评测脚本",
    "run_ab.py": "A/B 断言脚本",
    "run_ab_v2.py": "A/B 断言脚本（第二轮）",
    "build_repro_runs.py": "复现证据生成脚本",
    "check_repro_offline.py": "离线复现校验脚本",
    "tools/check_repro_offline.py": "离线复现校验脚本",
    "welcome-pr.yml": "新贡献者欢迎工作流",
    "calc_bench.py": "公开靶子评测脚本",
    "check_links.py": "链接检查脚本",
    "filter_volatile.py": "易变内容筛选脚本",
    "score_test.py": "测验评分脚本",
    "shard_batch.py": "分批脚本",
    "slot_labels.py": "字段标签表",
    "roadmap.json": "概念图谱数据",
    "repro_runs.json": "复现实跑汇总",
    "prompts.json": "提示词库数据",
    "eval_cases.json": "黑盒用例",
    "dry_run.ps1": "试跑脚本",
    "calc_bench.py": "公开靶子评测脚本",
    "calc_bench.upstream_baseline_report.json": "公开靶子上游基线报告",
    "calc_bench.reference_report.json": "公开靶子参考实现报告",
    "opensource_reference_prototypes.json": "开源原型快照清单",
    "evidence/opensource_reference_prototypes.json": "开源原型快照清单",
    "CODE_OF_CONDUCT.md": "行为准则",
    ".github/CODE_OF_CONDUCT.md": "行为准则",
    "SECURITY.md": "安全政策",
    "CONTRIBUTING.md": "贡献指南",
    "CITATION.cff": "引用元数据文件",
    "LICENSE-CONTENT": "内容知识共享许可证",
    "LICENSE": "代码许可证",
    "expected.txt": "预期输出",
    "smolagents_expected.txt": "smolagents 预期输出",
    "langgraph_expected.txt": "LangGraph 预期输出",
    "repro/expected.txt": "预期输出",
    "repro/report.example.json": "报告示例",
    "requirements.lock.txt": "依赖锁文件",
    "stations/08_frameworks_finetune/repro/requirements.lock.txt": "第 8 站依赖锁文件",
    "stations/08_frameworks_finetune/repro/": "第 8 站复现目录",
    "stations/08_frameworks_finetune/.venv": "第 8 站虚拟环境",
    "lane-c2.md": "C2 泳道记录",
    "site-home.png": "首页截图",
    "site-reader.png": "阅读页截图",
    "assets/readme/": "README 配图",
    "assets/readme/site-home.png": "首页配图",
    "chapter8_rerun.txt": "第 8 章重跑记录",
    "chapter10_extra_run.txt": "第 10 章补跑记录",
    "capabilities.md": "《能力终点》",
    "roadmap.md": "《路线与对账》",
    "misconceptions.md": "《误区清单》",
    "CHANGELOG.md": "《变更记录》",
    "sources.md": "《来源清单》",
    "coverage-gap.md": "《覆盖差距》",
    "known_uncertainties.md": "《已知不确定》",
    "external_landscape.md": "《外部生态调研》",
    "README.md": "《使用说明》",
    "team.md": "团队分工",
    "run_log.md": "运行日志",
    "task_output.md": "任务结论",
    "lessons.md": "复盘",
    "handoff_01_env.md": "环境核查交接",
    "handoff_02_audit.md": "证据审查交接",
    "synthesis.md": "《随手记提示词归纳》",
    "notes_ideas.md": "《随手记思路汇总》",
    "notes_batch3.md": "《第三批材料盘点》",
    "notes_batch4.md": "《第四批材料盘点》",
    "notes_batch5.md": "《第五批材料盘点》",
    "closure_batch4.md": "《第四批落地闭环》",
    "intake_playbook.md": "《材料入库方案》",
    "benchmarks.md": "《评测基准调研》",
    "rubric.md": "《评测 rubric》",
    "library.md": "《提示词库》",
    "corpus_cleaning.md": "《语料清洗记录》",
    "stations/02_context_rag/repro/state_check.py": "状态核查复现脚本",
    "stations/02_context_rag/repro/state_check_expected.txt": "状态核查复现预期输出",
    "stations/02_context_rag/repro/lazy_sweep.py": "前缀缓存延迟清扫复现脚本",
    "stations/02_context_rag/repro/lazy_sweep_expected.txt": "前缀缓存延迟清扫预期输出",
    "stations/05_memory_state/repro/memory_ops_hallucination.py": "记忆操作级幻觉复现脚本",
    "stations/05_memory_state/repro/memory_ops_hallucination_expected.txt": "记忆操作级幻觉预期输出",
    "stations/07_eval_evidence/repro/eval_contract_portability.py": "跨契约评测复现脚本",
    "stations/07_eval_evidence/repro/eval_contract_portability_expected.txt": "跨契约评测预期输出",
    "state_check.py": "状态核查复现脚本",
    "state_check_expected.txt": "状态核查复现预期输出",
    "lazy_sweep.py": "前缀缓存延迟清扫复现脚本",
    "lazy_sweep_expected.txt": "前缀缓存延迟清扫预期输出",
    "memory_ops_hallucination.py": "记忆操作级幻觉复现脚本",
    "memory_ops_hallucination_expected.txt": "记忆操作级幻觉预期输出",
    "eval_contract_portability.py": "跨契约评测复现脚本",
    "eval_contract_portability_expected.txt": "跨契约评测预期输出",
    "evidence.json": "结构化证据文件",
    "research/agent_ecosystem_2026/evidence.json": "扩展调研证据合同",
}


AUX_LABELS.update({
    "stations/00_baseline": "第 0 站材料", "stations/01_prompt": "第 1 站材料", "stations/02_context_rag": "第 2 站材料",
    "stations/03_tools_interfaces": "第 3 站材料", "stations/04_loop_harness": "第 4 站材料", "stations/05_memory_state": "第 5 站材料",
    "stations/06_multi_agent_graph": "第 6 站材料", "stations/07_eval_evidence": "第 7 站材料", "stations/08_frameworks_finetune": "第 8 站材料",
    "stations/09_capstone": "第 9 站材料",
    "stations/00_baseline/repro/llm_call_anatomy.py": "第 0 站复现（一次调用解剖）", "llm_call_anatomy.py": "一次调用解剖脚本",
    "stations/01_prompt/repro/prompt_ab.py": "第 1 站复现（提示词前后对照）", "prompt_ab.py": "提示词 A/B 对照脚本",
    "stations/02_context_rag/repro/mini_rag.py": "第 2 站复现（最小 RAG）", "mini_rag.py": "最小混合检索脚本",
    "stations/02_context_rag/repro/gssc_budget.py": "第 2 站复现（上下文预算）", "gssc_budget.py": "上下文预算四步脚本",
    "stations/03_tools_interfaces/repro/mini_tool_loop.py": "第 3 站复现（最小工具循环）", "mini_tool_loop.py": "最小工具循环脚本",
    "stations/04_loop_harness/repro/mini_harness.py": "第 4 站复现（最小 Harness）", "mini_harness.py": "最小 Harness 脚本",
    "stations/04_loop_harness/repro/reflection_anchor.py": "第 4 站复现（反思锚点）", "reflection_anchor.py": "反思锚点脚本",
    "stations/05_memory_state/repro/memory_lifecycle.py": "第 5 站复现（记忆生命周期）", "memory_lifecycle.py": "记忆生命周期脚本",
    "stations/06_multi_agent_graph/repro/mini_graph.py": "第 6 站复现（最小多角色图）", "mini_graph.py": "最小多角色图脚本",
    "stations/06_multi_agent_graph/repro/clean_context_review.py": "第 6 站干净上下文复核脚本", "clean_context_review.py": "干净上下文复核脚本",
    "stations/07_eval_evidence/repro/mini_eval.py": "第 7 站复现（最小评测）", "mini_eval.py": "最小评测脚本",
    "stations/08_frameworks_finetune/repro/smolagents_repro.py": "第 8 站复现（smolagents）", "smolagents_repro.py": "smolagents 复现脚本",
    "stations/08_frameworks_finetune/repro/langgraph_repro.py": "第 8 站复现（LangGraph）", "langgraph_repro.py": "LangGraph 复现脚本",
    "stations/09_capstone/repro/capstone_evaluator.py": "第 9 站复现（综合评测器）", "capstone_evaluator.py": "综合评测器脚本",
    "stations/09_capstone/repro/dry_run.ps1": "第 9 站试跑脚本", "dry_run.ps1": "第 9 站试跑脚本",
    "stations/09_capstone/repro/build_fixture.py": "第 9 站样例数据脚本",
    "stations/09_capstone/repro/": "第 9 站复现目录",
    "stations/08_frameworks_finetune/repro/": "第 8 站复现目录",
    "stations/08_frameworks_finetune/repro/smolagents_expected.txt": "smolagents 预期输出",
    "stations/08_frameworks_finetune/repro/requirements.lock.txt": "第 8 站依赖锁文件",
    "repro/requirements.lock.txt": "第 8 站依赖锁文件",
    "repro/llm_call_anatomy.py": "第 0 站复现（一次调用解剖）",
    "stations/09_capstone/repro/expected.txt": "第 9 站预期输出",
    "stations/09_capstone/work/参考项目_copy": "第 9 站参考项目副本",
    "fixtures/golden_50.json": "50 条黄金集样例数据",
    "report.example.json": "报告示例",
    "agent_task_baseline_v1.json": "任务基线样例",
    "translations_en.json": "英文版翻译对照",
    "pre_test.json": "前测题库",
    "entries_*.py": "提示词条目模块", "entries_external.py": "提示词条目模块（外部调研）", "entries_notes.py": "提示词条目模块（随手记）",
    "entries_notes_extra.py": "提示词条目模块（随手记补充）", "entries_notes_batch3.py": "提示词条目模块（第三批）", "entries_notes_batch4.py": "提示词条目模块（第四批）",
    "entries_platform.py": "提示词条目模块（平台原创）", "entries_reference.py": "提示词条目模块（参考项目）",
    "prompt_lab/entries_platform.py": "提示词条目模块（平台原创）", "prompt_lab/shards/": "提示词分批数据",
    "prompt_lab/notes_batchN.md": "《第 N 批材料盘点》", "prompt_lab/intake_playbook.md": "《材料入库方案》",
    "intake_manifest.json": "入库清单", "intake_shard_01..04.json": "入库分批清单",
    "prompt_library_eval.json": "提示词库静态评测报告", "eval_cases_v2.json": "黑盒用例（第二轮）",
    "evidence/personal_runs/artifacts/track_a/output_hashes.json": "路径 A 输出哈希",
    "evidence/personal_runs/artifacts/track_a2/output_hashes.json": "路径 A 第二模型输出哈希",
    "evidence/personal_runs/artifacts/track_a3/output_hashes.json": "路径 A 第三模型输出哈希",
    "evidence/personal_runs/artifacts/track_a4/_run_manifest.json": "路径 A 第四模型运行清单",
    "_run_manifest.json": "运行清单", "output_hashes.json": "输出哈希",
    "results/summary/output_hashes.json": "评分汇总与输出哈希清单",
    "assets/readme/stations.svg": "学习路线插图",
    "stations/00": "第 0 站", "stations/09": "第 9 站",
    "track_a2_second_model.json": "路径 A 第二模型实跑记录", "track_a3_third_model.json": "路径 A 第三模型实跑记录",
    "track_a3_third_model.prereg.json": "路径 A 第三模型预注册快照", "track_a4_fourth_model.json": "路径 A 第四模型实跑记录",
    "track_a4_v2_crosscheck.json": "路径 A 第四模型交叉核对记录", "track_a3_v2_crosscheck.json": "路径 A 第三模型交叉核对记录",
    "track_c_hello_agents.json": "路径 C hello-agents 实跑记录", "track_b_agent_team.json": "路径 B 团队协作记录",
    "evidence/personal_runs/track_a2_second_model.json": "路径 A 第二模型实跑记录",
    "evidence/personal_runs/track_a3_third_model.json": "路径 A 第三模型实跑记录",
    "evidence/personal_runs/prereg/track_a3_third_model.prereg.json": "路径 A 第三模型预注册快照",
    "evidence/personal_runs/artifacts/track_a3_v2_crosscheck.json": "路径 A 第三模型交叉核对记录",
    "evidence/personal_runs/track_a4_v2_crosscheck.json": "路径 A 第四模型交叉核对记录",
    "evidence/personal_runs/track_a3_v2_crosscheck.json": "路径 A 第三模型交叉核对记录",
    "evidence/personal_runs/artifacts/g9_bfcl/simple_java100/": "g9_bfcl simple_java 评分目录",
    "evidence/personal_runs/artifacts/g9_bfcl/full400/": "g9_bfcl full400 评分目录",
    "evidence/personal_runs/artifacts/ocr/": "OCR 入库回归产物",
    "evidence/personal_runs/artifacts/track_c/chapter8_run.txt": "第 8 章实跑记录",
    "result/BFCL_v4_<类别>_result.json": "BFCL 各类别生成结果",
    "track_a_blackbox_ab.json": "路径 A 黑盒 A/B 记录",
    "evidence/personal_runs/artifacts/track_c/": "路径 C 实跑证据", "evidence/personal_runs/artifacts/track_c/chapter4_run.txt": "第 4 章实跑记录",
    "chapter4_run.txt": "第 4 章实跑记录", "chapter7_run.txt": "第 7 章实跑记录", "chapter8_run.txt": "第 8 章实跑记录",
    "chapter9_run.txt": "第 9 章实跑记录", "extra_skills_run.txt": "扩展技能实跑记录",
    "request.json": "请求样例", "transcript.json": "会话转录", "generation_meta.json": "生成元数据",
    "generation_meta_simple_python.json": "simple_python 生成元数据", "generation_meta_simple_java.json": "simple_java 生成元数据",
    "generation_meta_simple_javascript.json": "simple_javascript 生成元数据",
    "score_summary_simple_python.json": "simple_python 评分汇总", "score_summary_simple_java.json": "simple_java 评分汇总",
    "score_summary_simple_javascript.json": "simple_javascript 评分汇总", "score_summary_multiple.json": "multiple 评分汇总",
    "score_summary_parallel.json": "parallel 评分汇总", "score_summary_parallel_multiple.json": "parallel_multiple 评分汇总",
    "score_summary_irrelevance.json": "irrelevance 评分汇总",
    "data_overall.csv": "BFCL 总评数据", "data_non_live.csv": "BFCL non-live 数据",
    "result/BFCL_v4_simple_python_result.json": "simple_python 生成结果", "score/BFCL_v4_simple_python_score.json": "simple_python 评分结果",
    "result/BFCL_v4_simple_java_result.json": "simple_java 生成结果", "score/BFCL_v4_simple_java_score.json": "simple_java 评分结果",
    "result/BFCL_v4_simple_javascript_result.json": "simple_javascript 生成结果", "score/BFCL_v4_simple_javascript_score.json": "simple_javascript 评分结果",
    "full400/score/BFCL_v4_simple_python_score.json": "full400 simple_python 评分结果",
    "simple_java100/score/BFCL_v4_simple_java_score.json": "simple_java 评分结果",
    "simple_javascript50/score/BFCL_v4_simple_javascript_score.json": "simple_javascript 评分结果",
    "multiple200/score/BFCL_v4_multiple_score.json": "multiple 评分结果",
    "parallel200/score/BFCL_v4_parallel_score.json": "parallel 评分结果",
    "parallel_multiple200/score/BFCL_v4_parallel_multiple_score.json": "parallel_multiple 评分结果",
    "irrelevance240/score/BFCL_v4_irrelevance_score.json": "irrelevance 评分结果",
    "full400/score_summary_simple_python.json": "full400 simple_python 评分汇总",
    "simple_java100/score_summary_simple_java.json": "simple_java 评分汇总",
    "simple_javascript50/score_summary_simple_javascript.json": "simple_javascript 评分汇总",
    "multiple200/score_summary_multiple.json": "multiple 评分汇总",
    "parallel200/score_summary_parallel.json": "parallel 评分汇总",
    "parallel_multiple200/score_summary_parallel_multiple.json": "parallel_multiple 评分汇总",
    "irrelevance240/score_summary_irrelevance.json": "irrelevance 评分汇总",
    "BFCL_v4_simple_python.json": "BFCL simple_python 原始输出",
    "BFCL_v4_<类别>_result.json": "BFCL 各类别生成结果", "score/BFCL_v4_<类别>_score.json": "BFCL 各类别评分结果",
    "NOTE-31_reconstructed.png": "NOTE-31 重绘截图", "NOTE-31_manual.txt": "NOTE-31 手录文本", "NOTE-31_ocr_result.json": "NOTE-31 OCR 结果",
    "try/except": "try/except", "jd_text/company/job_title/city/salary": "岗位字段",
    "input_tokens/output_tokens": "token 字段", "ChatMessage/ToolCall/TokenUsage": "消息 / 工具调用 / 用量类型",
    "basis/verbatim_quote/supersedes": "依据 / 原文 / 替代字段", "pos/neg/None": "正 / 负 / 空标签",
    "read/unit/data/live/external": "来源层级", "gate_staged/commit/range": "闸门类型",
    "errors_check.py": "错误检查脚本", "qa_tools.py": "问答工具", "qa_skills.py": "问答技能",
    "read_evidence/search_evidence": "证据检索工具", "routing.py": "模型路由模块", "reasoning.py": "推理档位模块",
    "memory_candidates.py": "记忆候选模块", "instruction_sop.py": "指令面治理脚本",
    "scripts/change_preflight.py": "变更预检脚本", "scripts/change_preflight": "变更预检脚本",
    "src/smolagents/agents.py:540-611,772-820,1276-1359": "smolagents 源码（agents.py）",
    "src/smolagents/agents.py:540-611": "smolagents 源码（agents.py）",
    "src/smolagents/agents.py": "smolagents 源码（agents.py）",
    ".venv/Lib/site-packages": "虚拟环境依赖目录",
    ".venv/Lib/site-packages/smolagents/agents.py:540-611,1276-1359": "smolagents 源码（agents.py）",
    ".venv/Lib/site-packages/smolagents/agents.py:540-611": "smolagents 源码（agents.py）",
    ".venv/Lib/site-packages/smolagents/agents.py": "smolagents 源码（agents.py）",
    ".venv/Lib/site-packages/langgraph/pregel/_loop.py:670": "LangGraph 源码（pregel/_loop.py）",
    ".venv/Lib/site-packages/langgraph/pregel/_loop.py": "LangGraph 源码（pregel/_loop.py）",
    ".venv/Lib/site-packages/langgraph/pregel/": "LangGraph 源码（pregel 目录）",
    "langgraph/pregel/_loop.py:670": "LangGraph 源码（pregel/_loop.py）",
    "langgraph/pregel/_loop.py": "LangGraph 源码（pregel/_loop.py）",
    "langgraph/pregel/main.py:3083,3554": "LangGraph 源码（pregel/main.py）",
    "langgraph/pregel/main.py": "LangGraph 源码（pregel/main.py）",
    "pregel/_loop.py:679-740": "LangGraph 源码（pregel/_loop.py）",
    "pregel/_loop.py": "LangGraph 源码（pregel/_loop.py）",
    "code/chapter4/Reflection.py": "hello-agents 第 4 章 Reflection 示例",
    "code/chapter4/ReAct.py": "hello-agents 第 4 章 ReAct 示例",
    "code/chapter4/ReAct.py:27": "hello-agents 第 4 章 ReAct 示例",
    "code/chapter4/Reflection.py:98": "hello-agents 第 4 章 Reflection 示例",
    "code/chapter7/my_simple_agent.py": "hello-agents 第 7 章示例", "code/chapter7/my_react_agent.py": "hello-agents 第 7 章示例",
    "code/chapter7/test_react_agent.py": "hello-agents 第 7 章示例", "code/chapter7/": "hello-agents 第 7 章示例",
    "code/chapter7": "hello-agents 第 7 章示例",
    "code/chapter8/03_WorkingMemory_Implementation.py": "hello-agents 第 8 章工作记忆示例",
    "code/chapter8/05_RAGTool_Advanced_Search.py": "hello-agents 第 8 章检索工具示例",
    "code/chapter8/06_Memory_Consolidation_Demo.py": "hello-agents 第 8 章记忆巩固示例",
    "code/chapter9/01_context_builder_basic.py": "hello-agents 第 9 章上下文装配示例",
    "code/chapter9/06_three_day_workflow.py": "hello-agents 第 9 章三段式流程示例",
    "code/chapter10/04_MCPTransport.py": "hello-agents 第 10 章 MCP 传输示例",
    "code/chapter10/07_SimpleA2AAgent.py": "hello-agents 第 10 章 A2A 示例",
    "code/chapter11/05_grpo_training.py": "hello-agents 第 11 章 GRPO 训练示例",
    "code/chapter12/02_bfcl_quick_start.py": "hello-agents 第 12 章 BFCL 示例",
    "code/chapter12/03_bfcl_custom_evaluation.py": "hello-agents 第 12 章 BFCL 示例",
    "code/chapter12/09_data_generation_win_rate.py": "hello-agents 第 12 章胜率数据示例",
    "03_WorkingMemory_Implementation.py": "hello-agents 第 8 章工作记忆示例",
    "05_RAGTool_Advanced_Search.py": "hello-agents 第 8 章检索工具示例",
    "06_Memory_Consolidation_Demo.py": "hello-agents 第 8 章记忆巩固示例",
    "01_context_builder_basic.py": "hello-agents 第 9 章上下文装配示例",
    "02_bfcl_quick_start.py": "hello-agents 第 12 章 BFCL 示例",
    "09_data_generation_win_rate.py": "hello-agents 第 12 章胜率数据示例",
    "05_grpo_training.py": "hello-agents 第 11 章 GRPO 训练示例",
    "07_SimpleA2AAgent.py": "hello-agents 第 10 章 A2A 示例",
    "ReAct.py": "hello-agents 第 4 章 ReAct 示例", "Reflection.py": "hello-agents 第 4 章 Reflection 示例",
    "my_simple_agent.py": "hello-agents 第 7 章示例", "my_react_agent.py": "hello-agents 第 7 章示例",
    "test_react_agent.py": "hello-agents 第 7 章示例", "test_*.py": "测试文件",
    "code/chapter4": "hello-agents 第 4 章示例", "code/chapter8": "hello-agents 第 8 章示例",
    "code/chapter9/02/03/04/05": "hello-agents 第 9 章其余示例", "code/chapter7/": "hello-agents 第 7 章示例",
    "03_note_tool_operations.py": "hello-agents 第 9 章笔记工具示例", "04_note_tool_integration.py": "hello-agents 第 9 章笔记工具集成示例",
    "models.py": "数据模型", "project/main.py": "hello-agents 项目示例入口",
    "trl/torch/transformers": "训练依赖（TRL / torch / transformers）",
    "evidence.json": "调研证据数据", "SKILL.md": "技能定义",
    "plugin/dsh": "插件目录", ".cursor/rules": "编辑器规则", ".ctx/parallel/reports/toc-fix-raw/check_toc.py": "过程脚本",
    ".ctx/parallel/reports/shots-b/": "过程截图", ".ctx/parallel/requests/lane-a.md": "泳道需求单",
    "eval_b_ui.py": "B 泳道界面评测脚本", "eval_c_ui.py": "C 泳道界面评测脚本", "eval_c_light_ui.py": "C 泳道浅色界面评测脚本",
    "eval_c_extra_ui.py": "C 泳道补充界面评测脚本",
    "hero.svg": "README 封面配图", "layers.svg": "五层骨架配图", "stations.svg": "学习路线配图", "workflow.svg": "流程图配图",
    "run1.txt": "实跑输出", "run3.txt": "实跑输出",
    "evidence/personal_runs/artifacts/track_a/<E01..E12>/<original|optimized>/run{1,2,3}.txt": "路径 A 各题实跑输出",
    "E06/original": "E06 原版输出", "artifacts/track_*": "各路径实跑产物",
    "prompt_library_translations_en/v1": "翻译版本 v1", "prompt_eval_cases/v2": "黑盒用例 v2",
    "personal_assertion_crosscheck/v1": "断言交叉核对 v1",
    ".tmp/round2/bfcl_report.md": "BFCL 实跑报告",
    "docs/context_audit": "调研文档", "reports/ctx_ablation": "上下文消融报告",
    "native-and-artifacts.md": "REA 说明文档", "javascript-applications.md": "REA 说明文档", "android-applications.md": "REA 说明文档",
    "runtime-observation.md": "REA 说明文档", "evidence-workflows.md": "REA 说明文档", "connection-and-recovery.md": "REA 说明文档",
    "testing.md": "REA 说明文档", "docs/architecture.mermaid": "REA 架构图", "docs/mcp-contracts.md": "REA MCP 契约文档",
    "docs/testing.md": "REA 测试文档", "docs/installation.md": "REA 安装文档",
    "src/domain/evidence.ts": "REA 领域类型", "scripts/scan-todos.mjs": "REA 脚本", "tests/conformance/readmeConsistency.test.ts": "REA 一致性测试",
    "src/domain": "REA 领域层", "src/contracts": "REA 契约层", "src/application": "REA 应用层", "src/cli": "REA 命令行层",
    "src/server": "REA 服务层", "实证留证目录*.json": "整证留证快照",
})


AUX_LABELS.update({
    "agent/": "Agent 轨道目录",
    "agent/capabilities/": "能力规范目录",
    "agent/protocols/": "契约文件目录",
    "agent/evals/": "自检用例目录",
    "agent/evals/basic-checks.jsonl": "基础自检集",
    "basic-checks.jsonl": "基础自检集",
    "human/": "人类轨道",
    "human/01-concepts/": "概念速通目录",
    "human/02-tutorials/": "教学实验目录",
    "examples/": "最小示例目录",
    "examples/01-hello-agent/": "示例 01 目录",
    "examples/02-tool-calling/": "示例 02 目录",
    "examples/01-hello-agent/hello_agent.py": "示例 01 脚本",
    "hello_agent.py": "示例 01 脚本",
    "examples/02-tool-calling/tool_calling.py": "示例 02 脚本",
    "tool_calling.py": "示例 02 脚本",
    "tools/public_paths_check.py": "公开路径门禁",
    "public_paths_check.py": "公开路径门禁",
    "tools/public_text.py": "展示层路径清洗脚本",
    "public_text.py": "展示层路径清洗脚本",
    "assets/readme/hero.svg": "封面图",
    "hero.svg": "封面图",
    "workbench.html": "架构交互工作台页面",
    "studio/build_workbench.py": "工作台单文件生成脚本",
    "build_workbench.py": "工作台单文件生成脚本",
    "studio/app.py": "工作台本地服务脚本",
    "app.py": "工作台本地服务脚本",
    "studio/archs.json": "工作台单一注册表",
    "archs.json": "工作台单一注册表",
    "studio/static/workbench_shared.js": "工作台共享核心脚本",
    "workbench_shared.js": "工作台共享核心脚本",
    "studio/static/workbench_core.js": "工作台前端核心脚本",
    "workbench_core.js": "工作台前端核心脚本",
    "studio/static/station.js": "工作站单页脚本",
    "station.js": "工作站单页脚本",
    "docs/pre-test-guide.md": "前测说明与画像读法",
    "pre-test-guide.md": "前测说明与画像读法",
    "docs/course-verification-map.md": "头部教程对照与验收映射",
    "course-verification-map.md": "头部教程对照与验收映射",
    "docs/teaching-pack-45min.md": "1 课时离线教学包",
    "teaching-pack-45min.md": "1 课时离线教学包",
    "studio/graph_core.js": "工作台图谱渲染脚本",
    "graph_core.js": "工作台图谱渲染脚本",
    "tools/repo_hygiene_check.py": "仓库卫生门禁",
    "repo_hygiene_check.py": "仓库卫生门禁",
    "AGENTS.md": "AGENTS（Agent 入口）",
    "data/learning_map.json": "学习导图数据",
    "learning_map.json": "学习导图数据",
    "data/flashcards.json": "速记卡数据",
    "flashcards.json": "速记卡数据",
})

AUX_LABELS.update({
    "research/agent_concepts_1231/repro_concept_mechanisms.py": "核心概念机制复现脚本",
    "repro_concept_mechanisms.py": "核心概念机制复现脚本",
    "research/agent_concepts_1231/": "核心概念补全调研资料",
    "research/agent_concepts_1231/README.md": "核心概念补全调研说明",
    "agent_concepts_1231/README.md": "核心概念补全调研说明",
    "research/bigtech_agent_architecture_1229/repro_bigtech_primitives.py": "三巨头原语复现脚本",
    "repro_bigtech_primitives.py": "三巨头原语复现脚本",
    "research/bigtech_agent_architecture_1229/": "三巨头架构调研资料",
    "research/five_articles_1230/repro_five_articles_math.py": "五篇文章数字复算脚本",
    "repro_five_articles_math.py": "五篇文章数字复算脚本",
    "research/five_articles_1230/": "五篇生产侧调研资料",
    "research/geneloop_luoping_1231/repro_geneloop_speech_math.py": "GeneLoop 与罗平数字复算脚本",
    "repro_geneloop_speech_math.py": "GeneLoop 与罗平数字复算脚本",
    "research/jd_config_harness_1231/repro_config_harness_check.py": "配置即架构核验脚本",
    "repro_config_harness_check.py": "配置即架构核验脚本",
    "research/jd_config_harness_1231/": "京东配置化 Harness 调研资料",
    "stations/04_loop_harness/repro/config_assembly.py": "第 4 站配置装配与回滚脚本",
    "config_assembly.py": "配置装配与回滚脚本",
    "stations/04_loop_harness/repro/harness_self_edit.py": "第 4 站自修改独立验证脚本",
    "harness_self_edit.py": "自修改独立验证脚本",
    "stations/07_eval_evidence/repro/paired_reuse_ledger.py": "第 7 站配对复用账本脚本",
    "paired_reuse_ledger.py": "配对复用账本脚本",
    "examples/03-context-and-tools/context_and_tools.py": "上下文配对与卸载示例脚本",
    "context_and_tools.py": "上下文配对与卸载示例脚本",
    "agent/evals/run_checks.py": "Agent 自检契约判定脚本",
    "run_checks.py": "自检契约判定脚本",
    "agent/evals/redline_gate.py": "红线自动检查脚本",
    "redline_gate.py": "红线自动检查脚本",
    "agent/evals/redline-fixtures.jsonl": "红线检查夹具",
    "redline-fixtures.jsonl": "红线检查夹具",
    "evidence/agent_eval/redline_gate/before_after.json": "红线检查前后对照记录",
    "evidence/agent_eval/redline_gate/compare_v1_v2.py": "红线检查前后对照复现脚本",
    "evidence/agent_eval/redline_gate/probes/": "红线探测样例目录",
    "evidence/agent_eval/redline_gate/": "红线检查证据目录",
    "before_after.json": "红线检查前后对照记录",
    "compare_v1_v2.py": "红线检查前后对照复现脚本",
    "selftest_v1.txt": "v1 自检输出",
    "selftest_v2.txt": "v2 自检输出",
    "fixtures_batch.json": "夹具批量判定结果",
    "data/concept_glossary.json": "术语与概念词典数据",
    "concept_glossary.json": "术语与概念词典数据",
    "tools/repo_hygiene_check.py": "仓库卫生门禁",
    "repo_hygiene_check.py": "仓库卫生门禁",
    ".github/workflows/validate.yml": "持续集成工作流",
    "validate.yml": "持续集成工作流",
    ".github/CONTRIBUTING.md": "贡献指南",
    "CONTRIBUTING.md": "贡献指南",
    ".github/SECURITY.md": "安全政策",
    "SECURITY.md": "安全政策",
    ".github/PULL_REQUEST_TEMPLATE.md": "拉取请求模板",
    "PULL_REQUEST_TEMPLATE.md": "拉取请求模板",
    "docs/audits/": "审计报告目录",
    "docs/release/": "发布准备目录",
    "docs/": "文档目录",
    "data/": "数据目录",
    "research/": "调研目录",
    "prompt_lab/notes/": "提示词思路目录",
    "prompt_lab/batches/": "批次过程稿目录",
    ".github/": "社区规范目录",
    "intake_ledger.json": "入库台账",
})


def _doc_label_map(doc_lib):
    full = {}
    base = {}
    for group in doc_lib:
        gl = group["label"]
        for item in group["items"]:
            rel, label = item["p"], item["l"]
            station = gl.startswith("第 ") and " 站 · " in gl
            if station:
                num = gl.split(" ")[1]
                disp = f"第 {num} 站{label}"
            elif gl == "提示词库" and label == "说明":
                disp = "提示词库说明"
            elif gl == "调研" and label == "指令面治理调研说明":
                disp = "指令面治理调研说明"
            else:
                disp = label
            full[rel] = disp
            bn = rel.rsplit("/", 1)[-1]
            if bn in ("讲义.md", "anchor.md", "failure.md", "quiz.md"):
                base.setdefault(bn, label)
            elif bn == "README.md":
                continue
            elif bn == "SKILL.md":
                continue
            elif bn in base and base[bn] != disp:
                base[bn] = None
            else:
                base[bn] = disp
    return full, {k: v for k, v in base.items() if v}


def _fmt_lines(lines):
    parts = [p.strip() for p in re.split(r"[,，、]", lines) if p.strip()]
    out = []
    for p in parts:
        p = p.replace("–", "-")
        out.append("L" + p)
    return "（" + "、".join(out) + "）"


def build_transformer(doc_lib, extra_full=None):
    full_docs, base_docs = _doc_label_map(doc_lib)
    if extra_full:
        full_docs = dict(full_docs)
        for rel, title in extra_full.items():
            full_docs.setdefault(rel, title)
        bn_counts = {}
        for rel in extra_full:
            bn = rel.rsplit("/", 1)[-1]
            if bn != "README.md":
                bn_counts[bn] = bn_counts.get(bn, 0) + 1
        for rel, title in extra_full.items():
            bn = rel.rsplit("/", 1)[-1]
            if bn != "README.md" and bn_counts.get(bn) == 1 and bn not in base_docs:
                base_docs = dict(base_docs)
                base_docs[bn] = title

    ref_re = re.compile(r"REF:([A-Za-z0-9_\u4e00-\u9fff./\-*]+?)(?::([0-9,\-–]+))?(?=$|[`\s）)，。、；：」』”])")
    bare_keys = sorted(
        set(REF_MODULES) | set(AUX_LABELS) | set(PRIVATE_DIRS) | set(full_docs) | set(base_docs),
        key=len, reverse=True,
    )
    bare_re = re.compile(
        r"(?<![A-Za-z0-9_./\-])(?P<path>" + "|".join(re.escape(k) for k in bare_keys) + r")(?::(?P<lines>[0-9,\-–]+))?(?![A-Za-z0-9_])"
    )
    fence_re = re.compile(r"(^|\n)(```.*?\n.*?```)", re.S)
    link_re = re.compile(r"\[([^\]\n]+)\]\(([^)\s]+?\.md)(#[^)\s]*)?\)")
    protect_re = re.compile(r"\]\([^)\s]+\)|(?:href|src)=\"[^\"]*\"|https?://[^\s)）>\"`]+|</?[A-Za-z][^>\n]*>")
    code_re = re.compile(r"`([^`\n]+)`")
    tok_re = re.compile(r"(?:(?P<ref>REF):)?(?P<path>[A-Za-z0-9_\u4e00-\u9fff./\-*]+?)(?::(?P<lines>[0-9,\-–]+))?")

    def label_for(path):
        if path in full_docs:
            return "《" + full_docs[path] + "》"
        if path in base_docs:
            return "《" + base_docs[path] + "》"
        for table in (AUX_LABELS, REF_MODULES, PRIVATE_DIRS):
            if path in table:
                return table[path]
        return None

    def ref_label(path, lines=None):
        label = REF_MODULES.get(path) or PRIVATE_DIRS.get(path)
        if not label:
            for k in sorted(REF_MODULES, key=len, reverse=True):
                if path.startswith(k):
                    label = REF_MODULES[k]
                    break
        if not label:
            for k in sorted(PRIVATE_DIRS, key=len, reverse=True):
                if path.startswith(k):
                    label = PRIVATE_DIRS[k]
                    break
        out = "参考项目·" + (label or "调研资料")
        if lines:
            out += _fmt_lines(lines)
        return out

    hbar_re = re.compile(r"(?:docs/)?chapter(\d+)/[^`\n]+?\.md(?::([0-9,\-–]+))?")
    extra_re = re.compile(r"Extra-Chapter/(Extra\d+)-[^`\n]+?\.md(?::([0-9,\-–]+))?")

    def hbar_label(chapter, lines, extra=None):
        if extra:
            out = "hello-agents 番外篇 " + extra
        else:
            out = "hello-agents 第 %s 章" % chapter
        if lines:
            out += _fmt_lines(lines)
        return out

    cmd_re = re.compile(r"^\s*(?:python3?|pip3?|npm|npx|git|cd|node|pwsh|powershell|bash|sh|curl|set|export|\.\\)(?:\s|$)")

    def inner_subs(text):
        hb = hbar_re.fullmatch(text)
        if hb:
            return hbar_label(hb.group(1), hb.group(2))
        ex = extra_re.fullmatch(text)
        if ex:
            return hbar_label(None, ex.group(2), ex.group(1))
        new = ref_re.sub(repl_ref, text)
        new = bare_re.sub(repl_bare, new)
        return new

    def repl_code(m):
        inner = m.group(1).strip()
        if inner in ("REF:", "REF:path:line"):
            return "参考项目行号"
        mm = tok_re.fullmatch(inner)
        if mm:
            path, lines, is_ref = mm.group("path"), mm.group("lines"), mm.group("ref")
            if is_ref:
                return ref_label(path, lines)
            label = label_for(path)
            if label:
                return label + (_fmt_lines(lines) if lines else "")
        if cmd_re.match(inner):
            return m.group(0)
        new = inner_subs(inner)
        if new != inner:
            return "`" + new + "`"
        return m.group(0)

    def repl_ref(m):
        return ref_label(m.group(1), m.group(2))

    def repl_bare(m):
        path, lines = m.group("path"), m.group("lines")
        label = label_for(path)
        if not label:
            return m.group(0)
        if lines:
            label += _fmt_lines(lines)
        return label

    def repl_link(m):
        text, target, anchor = m.group(1), m.group(2), m.group(3) or ""
        if not re.search(r"[A-Za-z0-9_\u4e00-\u9fff<>*-]+\.md|/", text):
            return m.group(0)
        tpath = target.lstrip("./")
        def wrap(label):
            return label if ("《 " in label or label.startswith("《") or label.startswith("http")) else "《" + label + "》"
        if tpath in full_docs:
            return "[" + wrap(full_docs[tpath]) + "](" + target + anchor + ")"
        bn = tpath.rsplit("/", 1)[-1]
        if bn in base_docs:
            return "[" + wrap(base_docs[bn]) + "](" + target + anchor + ")" 
        return m.group(0)

    def clean_prose(text):
        text = link_re.sub(repl_link, text)
        saved = []

        def keep(m):
            saved.append(m.group(0))
            return "\x00" + str(len(saved) - 1) + "\x00"

        text = protect_re.sub(keep, text)
        text = code_re.sub(repl_code, text)
        text = code_re.sub(keep, text)
        text = ref_re.sub(repl_ref, text)
        text = bare_re.sub(repl_bare, text)
        for _ in range(4):
            if "\x00" not in text:
                break
            for i, s in enumerate(saved):
                text = text.replace("\x00" + str(i) + "\x00", s)
        return text

    def transform(text):
        out = []
        pos = 0
        for m in fence_re.finditer(text):
            start = m.start(2)
            out.append(clean_prose(text[pos:start]))
            out.append(m.group(2))
            pos = m.end()
        out.append(clean_prose(text[pos:]))
        return "".join(out)

    return transform