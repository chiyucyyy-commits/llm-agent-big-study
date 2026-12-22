## 改动说明

<!-- 一句话说明改了什么、为什么改 -->

## 影响范围

- [ ] 文档或索引
- [ ] 提示词库（只改 `prompts.json` 并重跑生成）
- [ ] 校验脚本或 CI
- [ ] 冻结证据未回写

## 提交前自检

- [ ] 已运行 `python -X utf8 tools/repo_hygiene_check.py`，无本机路径、密钥、会话标识或隐私信息
- [ ] 已运行 `python -X utf8 tools/build_index.py`，新文档已登记且相对链接有效
- [ ] 已运行 `python -X utf8 tools/validate_platform.py`
- [ ] 涉及口径或判据变化时已更新 `CHANGELOG.md`
