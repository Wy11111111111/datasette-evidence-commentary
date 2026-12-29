# Datasette 证据关联的结果解说插件（中文说明）

这是 **A2 — Datasette — Evidence-linked result commentary** 的课程项目实现。
完整技术说明、评估和英文文档见 [README.md](README.md)。

## 已完成的内容

- 对有限行数的数据表/视图生成证据快照；输出渲染器为
  `/<数据库>/<表>.evidence`，也提供显式的读者页面操作。
- 用 Python 计算确定性的统计量（行数、列数、数值列计数、非空/空值/去重、
  数值列最小值/最大值/均值/中位数），标签稳定，并为每个统计量写明定义。
- 只把**标签占位符、定义、列名**发给 Ollama，不发送原始数据行，也不发送
  已计算出的原始数值；模型只能引用实际发送过的标签，返回文字里不允许出现
  任何未替换的数字字符。
- 模型输出先经过严格 JSON/类型/长度/标签校验；失败就拒绝，不显示模型文字。
  统计量格式/行数/截断提示由程序生成，不依赖模型是否“自觉”。
- 完整流程：**选择或导入数据 → 确认分析范围 → 查看统计结果 → 生成报告 →
  人工编辑和审核 → 导出**。
- 首页除了已加载的表，也支持上传 UTF-8 `.csv`。导入数据写入插件自己的独立
  SQLite 文件（`import_dir`，默认 `.datasette-evidence-imports`），不加入
  Datasette 数据库列表，也不修改原始数据库。默认分析 50 行、默认最多 500 行；
  页面可以自行填写行数，并在源数据不超过上限时一键选择分析全部行。
- 点击模型生成后显示加载动画和已等待时间，本地模型即使需要几分钟也有明确反馈。
- 生成的报告先以完整阅读视图打开，并用不同的卡片和标签区分 **Ollama AI 生成**
  与**固定统计模板**，同时显示当前数据集、生成方式、模型名称和审核状态。
  只有点击 **Edit report** 才进入分段编辑；左侧编辑区固定高度、内部鼠标滚轮
  滚动，右侧预览保持可见。底部固定操作栏包含编辑、审批、重新生成、模板和导出；
  有手动修改或已有审批时，重新生成会先确认是否覆盖，手动修改后审批自动撤销。
- 人工点击 **Approve wording** 后才能导出 Markdown / 独立 HTML / JSON；导出包含
  完整统计数据、生成方式、模型名称和自动截断提示。
- 插件只读：新开只读 SQLite 连接，启用 `PRAGMA query_only=ON`，不调用任何写接口。
- 75 个离线自动化测试全部通过，覆盖空表、截断、恶意文本、XSS、CSRF、
  标识符注入、非法/超长模型输出、只读不修改，以及 CSV 上传、分析范围和
  阅读/编辑界面结构等。
- 用 20 个合成案例对比“只给统计、不用模型”的基线；已跑两轮真实本地模型：
  `qwen2.5:7b` + Ollama 0.5.7，以及 `qwen3.5:4b` + Ollama 0.40.24
  （`think=false`、最多 16 段）。两轮输出和逐例评审均已保存。

![证据快照页面](docs/screenshots/evidence-page.png)

## 本地运行（Windows PowerShell）

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe scripts\seed_demo.py
.\.venv\Scripts\python.exe -m datasette demo\demo.db --port 8001
```

打开 <http://127.0.0.1:8001/-/evidence-commentary>。可以选择
`workshop_feedback`，或在 **Import a CSV file** 区域上传自己的 UTF-8 CSV。
没有启动 Ollama 也可以点击 **Use statistics-only wording** 查看完整的统计基线
流程，再点击 **Edit report** 查看编辑与固定操作栏。

使用模型时先启动 `ollama serve`，确保已安装 `qwen2.5:7b`（或
在 Datasette metadata 中改 `model_name`）。模型接口和允许主机在
[docs/ollama-integration.md](docs/ollama-integration.md) 说明。

## 20 个案例的结论

本地 Qwen2.5 7B 在这套严格规则下：

- 19 个非空案例中，14 个通过校验，5 个被拒绝（拒绝比让错误文字显示更好）；
- 通过校验的 14 个草稿都覆盖了所有列；
- 但 13 个“完整结果”的通过稿里，有 11 个错误地暗示“数据不完整/还有更多行”；
- 基线在 20 个案例中胜出 18 个，模型在 1 个真实截断案例
  （`truncated_clinic`）更有用，空表案例两者相同（平局）。

结论：**人工审核和“只用统计”的基线不能省。** 详细数据、输出原文和局限见
[evaluation/REPORT.md](evaluation/REPORT.md) 与
[逐例评审](evaluation/results/qwen2.5-7b/review.md)。

### 追加测试：Qwen 3.5 4B

`qwen3.5:4b`（4.2B，Q4_K_M）明显更好，但需要用较新的 Ollama 运行时
（本机旧版 0.5.7 拉取该标签会返回 HTTP 412；实测用便携版 Ollama 0.40.24）。
推荐配置是 `model_name="qwen3.5:4b"`、`think=false`、`max_paragraphs=16`。
不设置 `think` 时该模型默认开启思考，实测很慢并会超时。

- 19 个非空案例：19 个全部通过；空表仍不调用模型；
- 20 个案例中模型模式胜 13、基线胜 6、平局 1；
- 通过稿平均覆盖 95.4% 的统计量，Qwen2.5 为 74.9%；
- 平均响应 4.57 秒，Qwen2.5 为 7.22 秒；
- 它不再把 0/1 标记说成“解决时间”，也不再混淆去重数和非空数；
- 但仍较啰嗦，有时漏掉某列的全部数值统计量（`negative_changes` 的
  `balance`、`binary_flags` 的 `reopened`），仍有 5 个完整数据案例被它错误地
  说成“不代表整个数据集/有隐藏行”。

详细对比见[评估总报告](evaluation/REPORT.md)和
[Qwen3.5 逐例评审](evaluation/results/qwen3.5-4b/review.md)。默认配置仍保留
Qwen2.5 7B 以兼容已安装的 Ollama；要启用 Qwen3.5 可在 metadata 中改模型名、
`think=false`、`max_paragraphs=16`，并升级 Ollama 运行时。
