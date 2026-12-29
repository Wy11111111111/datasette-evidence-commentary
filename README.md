# Evidence-linked result commentary for Datasette

*[中文说明 / Chinese quick guide](README.zh-CN.md)*

A Datasette plugin for **A2 — Evidence-linked result commentary** (Godiva Digital
Labs placement pack, 2026 cohort).

It reads a small, bounded result from a published SQLite table, or from a CSV
that the reader imports into a separate plugin-owned store. It computes
deterministic statistics with written definitions, and asks an approved local
Ollama model for plain-language wording that cites those statistics by label.
The generated report opens in a complete read view; a reader can then choose
**Edit report**, validate changes, approve the wording and export it with the
evidence snapshot. The plugin never writes to the source database.

> **Project status (29 December 2026).** The implementation, demo, offline
> tests, live Ollama smoke test and twenty-case evaluation are complete and
> pushed to
> [Wy11111111111/datasette-evidence-commentary](https://github.com/Wy11111111111/datasette-evidence-commentary)
> (`main`).

![Evidence snapshot page](docs/screenshots/evidence-page.png)

## What is implemented

| Brief requirement | Where it lives |
| --- | --- |
| Register an output renderer and explicit reader action | `register_output_renderer` exposes `/<db>/<table>.evidence`; a table action opens the reader page; both **Generate draft with Ollama** and **Use statistics-only wording** are explicit POST actions |
| Deterministic statistics with stable labels and written definitions | [evidence.py](src/datasette_evidence_commentary/evidence.py), [statistics reference](docs/statistics.md) |
| Bounded request to an approved model endpoint, strict label validation | [model.py](src/datasette_evidence_commentary/model.py): byte caps, allow-listed host, JSON schema, label allow-list, no literal numeric characters |
| Show displayed row count and truncation notice | Evidence page, reader preview, generated text, exports and every JSON snapshot carry actual `rows_shown` / `rows_total` / `rows_omitted`; the notice cannot be edited away |
| Read-first commentary, edit/approve dock and export | [render.py](src/datasette_evidence_commentary/render.py) and [commentary.js](src/datasette_evidence_commentary/static/commentary.js): the complete report opens first, **Edit report** opens a fixed-height scrollable editor beside a sticky preview, and a fixed action bar holds edit, approve, regenerate and export. Exports are Markdown, standalone HTML or JSON with the full snapshot |
| CSV import and selectable analysis range | [imports.py](src/datasette_evidence_commentary/imports.py): upload a UTF-8 CSV into a separate plugin-owned SQLite store, then choose how many rows to analyse, with an all-rows option when the source fits the configured limit |
| Offline tests for empty, truncated, hostile and imported data | 75 tests in [tests/](tests); no network or live model is used |
| Twenty-case evaluation against a statistics-only baseline | Two local models compared: [evaluation/REPORT.md](evaluation/REPORT.md), [Qwen2.5 7B run](evaluation/results/qwen2.5-7b/review.md), [Qwen3.5 4B run](evaluation/results/qwen3.5-4b/review.md) |
| Team workflow, PR review, stand-ups and logs | [CONTRIBUTING.md](CONTRIBUTING.md), [PR template](.github/PULL_REQUEST_TEMPLATE.md), and meeting/work-log templates in [docs/meetings/](docs/meetings/) and [docs/work-logs/](docs/work-logs/) |

## How the trust rules are enforced

1. **Every reader-visible number comes from application computation.**
   Statistics are computed in Python from displayed rows. The model receives a
   placeholder handle and definition for each statistic — not the raw figure —
   and returns text containing labels such as `[c04.mean]`. Strict validation
   accepts only labels that were actually sent, rejects literal numeric
   characters anywhere in narrative fields, and normalises accepted brackets to
   `{{c04.mean}}`. The reader UI and exports substitute only the application's
   `display` value. During editing, any raw numeral disables approval and export,
   and the reader preview keeps the last valid wording.
2. **Explanation text is reviewed before use.** The generated wording opens as a
   complete report in a read view, clearly labelled with the dataset, generation
   method and configured model. The reader enters the multi-field editor only by
   clicking **Edit report**; while editing, the left editor scrolls internally
   and the preview stays alongside. A fixed action bar holds edit, approve,
   regenerate and export controls. Exports stay disabled until the reader clicks
   **Approve wording**; editing after approval revokes approval, and regeneration
   asks before replacing manual edits. Approval is deliberately a
   browser-session action; it is not persisted or tied to an authenticated
   identity.
3. **The plugin never writes to the database.** `load_snapshot` opens a fresh
   connection with `Database.connect(write=False)` (Datasette uses `mode=ro` or
   `immutable=1`), sets `PRAGMA query_only=ON`, reads the count and rows inside
   one read transaction, and closes it. It never calls a write API or exposes
   reader-controlled SQL. The only SQL text is generated from a matched
   `sqlite_master` name quoted as an identifier.

Hostile cell values never enter the model request. They are HTML-escaped in the
page, encoded safely in embedded JSON, shortened only for preview, and sent to
model-facing strings only when we intentionally include a sanitised column name
and definition. Downloads are generated in the browser from the same in-memory
snapshot; no new database read occurs at export time.

See [docs/trust-model.md](docs/trust-model.md) for the threat model and known
limits.

![Editable commentary with live reader preview](docs/screenshots/commentary-editor.png)

## Quick start

Requirements: Python 3.10+ and, for model drafts, a local
[Ollama](https://ollama.com/) daemon. The committed demo needs no model call.

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
.\.venv\Scripts\python.exe scripts\seed_demo.py
.\.venv\Scripts\python.exe -m datasette demo\demo.db --port 8001
```

Open <http://127.0.0.1:8001/-/evidence-commentary>. Choose a loaded table such as
`workshop_feedback`, use the table's **Table actions** menu, or upload a UTF-8
CSV in the **Import a CSV file** section. The default analysis range is 50 rows
and the default maximum is 500; the range panel lets the reader enter another
limit or choose **Analyse all N rows** when the source fits the configured
maximum. To try the model action, start Ollama and make sure the configured
model exists:

```powershell
ollama serve
ollama list
ollama pull qwen2.5:7b   # only if it is not installed
```

The default model is `qwen2.5:7b` at
`http://127.0.0.1:11434/api/chat`. **Use statistics-only wording** works with no
model at all.

**Qwen 3.5 4B is also tested and performed better**, but the `qwen3.5:4b` tag
requires a newer Ollama runtime (the installed 0.5.7 refused the tag with HTTP
412; the evaluation used portable Ollama 0.40.24). Configure it in metadata with
`"model_name": "qwen3.5:4b"`, `"think": false` and `"max_paragraphs": 16`.
Leaving `think` unset means the model's default, which for this tag is thinking
mode and was much slower in the probe. `tests` and the default remain
Qwen2.5-compatible.

On macOS/Linux use the equivalent `python -m venv`, `.venv/bin/python`,
`.venv/bin/datasette` commands.

An evaluated environment snapshot is in [requirements.lock](requirements.lock).
It was taken after a successful run with Python 3.12 and Datasette 0.65.7.

## Using the pages

- The intended flow is **choose or import data → confirm analysis range → review
  statistics → generate report → edit and approve → export**.
- `GET /-/evidence-commentary` lists permitted file-backed tables and views and
  recent CSV imports. `POST /-/evidence-commentary/import` accepts one UTF-8
  `.csv` file. The uploaded rows are copied to a separate SQLite file under
  `import_dir`; the file is not added to Datasette's database list, and the
  original database is never modified.
- A table's action menu and the registered `.evidence` output format link to
  `/database/table.evidence` (add `?_size=50` to change its bound).
- The reader page shows the bounded rows, every statistic with its definition,
  the actual displayed/source row counts, the analysis-range selector and an
  explicit completeness notice.
- **Generate draft with Ollama** sends only computed evidence to the configured
  endpoint. While the request runs, the page shows a spinner and elapsed time
  so a slow local model does not look like a failed request. **Use
  statistics-only wording** is deterministic and never leaves the application.
- The report then opens in a complete read view. Its context cards show the
  current dataset, generation method, model name and review status; AI-generated
  and fixed-template reports also use different accent colours and badges.
  Select **Edit report** to open the editor. Keep figures as `{{label}}`
  placeholders (the editor inserts them for you); raw numerals and HTML-like
  angle brackets make the draft invalid. The **Done editing** control returns to
  the read view.
- Use the fixed action bar to edit, approve, regenerate with Ollama, use the
  template or export Markdown, HTML and JSON. Regeneration asks for confirmation
  when there are manual edits or an approval to replace. The export includes the
  placeholder-written wording, resolved wording, automatic notice, generation
  method/model, cited statistics and the complete statistic set with raw values.

The JSON evidence renderer is also available without the UI:

```text
GET /-/evidence-commentary/demo/workshop_feedback?limit=50&format=json
GET /-/evidence-commentary/imports/<32-hex-import-id>?limit=50&format=json
GET /demo/workshop_feedback.evidence?_size=50
```

## Configuration

Plugin settings live under `plugins.datasette-evidence-commentary` in Datasette
metadata. Example `metadata.json`:

```json
{
  "plugins": {
    "datasette-evidence-commentary": {
      "model_endpoint": "http://127.0.0.1:11434/api/chat",
      "model_name": "qwen2.5:7b",
      "allowed_model_hosts": ["127.0.0.1", "localhost", "::1"],
      "default_limit": 50,
      "max_limit": 500,
      "max_import_bytes": 2000000,
      "max_import_rows": 5000,
      "max_import_columns": 100,
      "import_dir": ".datasette-evidence-imports",
      "timeout_seconds": 60
    }
  }
}
```

Start Datasette with `--metadata metadata.json`. Defaults and bounds are explicit
in [config.py](src/datasette_evidence_commentary/config.py). The endpoint must
be an Ollama-compatible `/api/chat` URL on a host listed in
`allowed_model_hosts`; remote hosts must use HTTPS. No reader-controlled value
can change the endpoint. No API key is handled by this plugin; use a local
daemon or an approved network/authenticated gateway in front of it.

Other important defaults: `max_prompt_chars=12000`,
`max_request_bytes=65536`, `max_response_bytes=32768`, `num_predict=700`,
`max_paragraphs=5`, `max_caveats=2`, `think=null` (leave the runtime/model
default untouched unless explicitly set), deterministic `temperature=0`.
`default_limit` must not exceed `max_limit`; `max_limit` is capped at 2000.
Import settings are bounded in the same way: `max_import_bytes` is 1,000 to
10,000,000, `max_import_rows` is 1 to 100,000, and `max_import_columns` is 1 to
500. `import_dir` is a local directory path and is excluded from Git by the
default `.gitignore`.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The suite is offline: Ollama transport is mocked with `httpx.MockTransport`;
Datasette runs in-process against temporary SQLite files. It covers deterministic
statistics, NULL/mixed/BLOB/long values, empty and truncated results, SQL
identifier injection, read-only file checks, CSRF rejection, permissions,
hostile cell HTML, strict model validation (including fullwidth/Arabic digits and
duplicate JSON keys), request/response caps, one live-HTTP-client contract test,
and read-only non-mutation across every route. The suite also covers CSV upload
validation and storage, the imported-data workflow, range controls, the
read-first report markup, the fixed action dock, empty-result model skipping and
the browser-side loading/editing hooks. A browser-level review of the read/edit
flow, internal editor scrolling, sticky preview, loading timer, approval,
revocation, regeneration confirmation and exports was also run during
development; its step-by-step check script is not part of the committed test
suite because it needs a real Chrome process.

See [docs/testing.md](docs/testing.md) for the test map and exact verification
commands used on 29 December 2026.

## Evaluation

Two local models were compared on the same 20 synthetic cases against the
deterministic statistics-only baseline:

| Model / runtime | Drafts accepted | Baseline wins | Model wins | Tie | Avg. coverage of statistics |
| --- | ---: | ---: | ---: | ---: | ---: |
| `qwen2.5:7b` / Ollama 0.5.7 | 14 / 19 | 18 | 1 | 1 | 74.9% |
| `qwen3.5:4b` / Ollama 0.40.24, `think=false`, max 16 paragraphs | **19 / 19** | **6** | **13** | 1 | **95.4%** |

Qwen3.5 4B is clearly better on this suite: fewer rejections, fewer false
partial-data warnings, no invented “resolution time” interpretation of 0/1
flags, and 4.57 s mean latency versus 7.22 s. It still omits numeric summaries
in a couple of cases and falsely calls five complete results partial. The
baseline still wins those six cases where full numeric coverage or strictly safe
wording matters more than readable named-column prose.

Read the [evaluation report](evaluation/REPORT.md),
[Qwen2.5 case-by-case review](evaluation/results/qwen2.5-7b/review.md),
[Qwen3.5 case-by-case review](evaluation/results/qwen3.5-4b/review.md), and
[Qwen3.5 captured outputs](evaluation/results/qwen3.5-4b/outputs.md). The
protocol is deliberately modest: two small local models, synthetic cases, one
internal reviewer. It is a finding about this setup, not a universal ranking.

Reproduce with a live local Ollama daemon:

```powershell
.\.venv\Scripts\python.exe -m evaluation.run_evaluation --model qwen2.5:7b
.\.venv\Scripts\python.exe evaluation\analyze_results.py

# Qwen 3.5 4B profile (requires newer Ollama; not the installed 0.5.7):
.\.venv\Scripts\python.exe -m evaluation.run_evaluation --model qwen3.5:4b --think false --max-paragraphs 16
.\.venv\Scripts\python.exe evaluation\analyze_results.py --results evaluation\results\qwen3.5-4b\results.json
```

## Repository map

```text
src/datasette_evidence_commentary/
  evidence.py      bounded read-only snapshot + statistics definitions
  imports.py       bounded CSV import into a separate local analysis store
  config.py        allow-listed endpoint + explicit limits
  model.py         Ollama transport, prompt packing, strict validation
  baseline.py      deterministic statistics-only wording
  render.py        accessible HTML pages
  static/          self-contained CSS and browser-side validation/export
  __init__.py      Datasette hooks and routes
tests/             75 offline tests
evaluation/        cases, harness, raw results, review and report
docs/              trust model, statistics, Ollama guide, minutes/log templates
scripts/seed_demo.py
```

## Known limits and next steps

- The model request intentionally passes **placeholder handles instead of raw
  figures**. This prevents copying and rounding but limits the model's ability to
  compare magnitudes. That trade-off is visible in the evaluation and should be
  discussed before trying a different prompt or model.
- The local 7B model invented unsupported caveats and sometimes misinterpreted
  column semantics. The human review gate is essential, and the baseline should
  remain the safe default for automatic or complete-result use.
- Evidence previews require a file-backed SQLite database. Private in-memory
  databases and writes are deliberately unsupported.
- Imported CSV files are copied to `import_dir` unencrypted and persist until an
  administrator removes them. There is no delete/rename UI yet. The landing page
  is protected by `view-instance`; anyone who can open it can see the import
  list and import IDs. Use non-sensitive data and apply Datasette permissions
  accordingly.
- Approval/export is client-side and not an audit trail. If the team later adds
  saved approval, it must live outside the source database or in a clearly
  separate application store.
## Credits and licence

Original project code for the placement team. Built for Datasette, © Simon
Willison and contributors, Apache-2.0. This is an independent educational plugin,
not an official Datasette or Godiva Digital Labs release. See [LICENSE](LICENSE).
