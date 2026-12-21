# 截图 OCR 入库辅助：NOTE-31 回归样例

用途：给本地 Ollama 视觉模型 `minicpm-v:8b` 一个辅助入口，把图片里的提示词转成可核对的草稿。脚本只输出 JSON，不直接改台账、不把 OCR 文本自动升级为已核实条目。

## 样例边界（先看这条）

- 原始上传截图没有保存在本机工作区附件目录中，无法取得原始像素文件。
- 因此本回归用 NOTE-31 的**人工转写原文**渲染了一张 1680×1948 的重建长图 `NOTE-31_reconstructed.png`，再让 `minicpm-v:8b` 转写并与 `NOTE-31_manual.txt` 比较。
- 这能验证“图片→本地模型→文本→与人工稿比对”的链路与误差形态，但**不是**原始手机截图的真实 OCR 准确率，不能拿来推算真实截图场景的准确率。

## 实际结果（2026-12-21，operator=assistant）

| 项 | 值 |
|---|---|
| 模型 | `minicpm-v:8b`，Ollama native `/api/chat`，`temperature=0`，`num_predict=2048`，`num_ctx=8192` |
| 耗时 | 135.87 秒 |
| 结束原因 | `stop` |
| 人工稿字符数 / OCR 字符数 | 3486 / 3520 |
| 字符相似度（去标点归一后） | 0.9797 |
| 词序列相似度 | 0.9740 |
| 人工稿非空行数 / 归一后完全命中行数 | 19 / 8（0.4211） |
| 产物 | `NOTE-31_ocr_result.json`（含原始输出、图片哈希、对比指标） |

## 误差形态

- 标签漂移：`<prompts>` 被写成 `<prompt>`，`<safety>` 标签未保留。
- 语义反转：`what it must never do` 被读成 `what it must always do`；这是最危险的一类错误，入库前必须人工核对否定词与安全条款。
- 词级改写：`a copy-paste prompt` 被写成 `a copy-paste template`；尾部出现重复与错拼的账号名。
- 行结构：模型合并/重排了换行，所以精确行命中只有 8/19；字符与词相似度高不代表可以直接复制进台账。

结论：`tools/ocr_screenshot_intake.py` 可以作为截图入库的草稿辅助，输出必须经过人工 diff 与否定词核对；当前不能替代人工转写，也不能自动判定 OCR 通过。

## 复跑

```powershell
python -X utf8 tools/ocr_screenshot_intake.py --selftest
python -X utf8 tools/ocr_screenshot_intake.py --image evidence/personal_runs/artifacts/ocr/NOTE-31_reconstructed.png --reference-file evidence/personal_runs/artifacts/ocr/NOTE-31_manual.txt --out evidence/personal_runs/artifacts/ocr/NOTE-31_ocr_result.json --model minicpm-v:8b --num-predict 2048
```