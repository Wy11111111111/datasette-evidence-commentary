# Xinyu Wu — Week 2 test log | 吴欣雨第二周测试记录

## Week 2 · 15–22 December 2026

I used the supplied SQLite demo in Docker. The empty table retained its column names, the feedback preview showed 25 of 36 rows and the special-content table displayed HTML-like input as text. Typing a literal number into the draft blocked approval and export. After an initial timeout, I retried with a 300-second timeout and saw a Qwen draft pass the evidence check. This did not establish the accuracy of every sentence.

**Test evidence.** On `checkins_empty`, both row counts were zero. On `red_team_examples`, four rows were visible. On `workshop_feedback`, 11 rows were omitted. Entering `123` triggered the validation warning.

## 第二周 · 2026 年 12 月 15–22 日

我在 Docker 中使用项目提供的 SQLite 示例库。空表保留列名，反馈表预览显示 36 行中的 25 行，特殊内容表把类似 HTML 的内容显示为文本。在草稿中直接输入数字后，审批和导出被禁用。首次模型请求超时，将等待时间设为 300 秒后重试，页面显示千问草稿并通过证据校验。文字是否准确仍需人工审核。

**测试记录。** `checkins_empty` 的总行数和预览行数均为零，`red_team_examples` 显示四行，`workshop_feedback` 有 11 行未计入统计。直接输入 `123` 触发校验警告。
