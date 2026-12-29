# Xinyu Wu — Week 3 test log | 吴欣雨第三周测试记录

## Week 3 · 29 December 2026

I ran the plugin tests and then the complete offline suite in Docker. The 15 plugin checks are included in the 62 total. They covered truncation, HTML escaping, rejection of submissions without a CSRF token, handling of invalid model output and unchanged database files on the tested paths. The offline tests used simulated responses and did not measure live Qwen performance.

**Manual observations.** The home page listed three demo tables and one view. I could not find an upload control. Regeneration retained the 25-row limit and the warning about 11 excluded rows. Both draft types used the same long editor. I could not tell whether a new model request was still running or find regeneration easily. The outcome of that request remains unconfirmed.

**Recommendations for review.** Add a dataset selector and import guidance, offer all 36 rows when permitted, show generation progress and draft source, and present the report before editing. Keep approval and export accessible and confirm before overwriting edits. Retest both modes after changes. Next, compare model drafts with the statistics-only baseline across 20 cases.

## 第三周 · 2026 年 12 月 29 日

我在 Docker 中先运行插件专项测试，再运行完整离线套件。全部 62 项已包含 15 项插件测试，覆盖截断提示、HTML 转义、缺少 CSRF 令牌时拒绝提交、无效模型输出处理和所测路径下数据库文件不变。离线测试模拟模型响应，未衡量千问的实际推理表现。

**手动体验。** 首页列出三张示例表和一个视图，未找到上传入口。重新生成沿用 25 行上限，持续提示有 11 行未纳入统计。两种草稿共用较长的编辑页，等待时难以判断模型是否仍在运行，重新生成按钮也不易找到。此次请求的最终状态尚未确认。

**待讨论建议。** 增加数据集切换和导入说明，在允许范围内提供全部 36 行选项，显示生成状态与草稿来源，先展示报告再按需编辑。让审批和导出按钮易于找到，覆盖修改前先确认。待改动落地后复测两种模式。下一步准备对比 20 个案例中的模型草稿与纯统计基线。

## Test evidence / 测试记录

Docker · Linux · Python 3.12.16 · pytest 8.4.2 · 2026-12-29

Terminal summaries transcribed from my screenshots / 根据本人终端截图摘录

```text
docker exec evidence-qwen python -m pytest -o addopts= -v tests/test_plugin.py
15 passed in 9.74s

docker exec evidence-qwen python -m pytest -o addopts= -v
62 passed in 9.05s
```

| Test file / 测试文件 | Passed / 通过 |
| --- | ---: |
| [test_evidence.py](../../tests/test_evidence.py) | 14 |
| [test_model.py](../../tests/test_model.py) | 33 |
| [test_plugin.py](../../tests/test_plugin.py) | 15 |
| Total / 合计 | 62 |

Earlier assistant-run checks are excluded from the totals. / 助手前期代跑结果未重复计入。
