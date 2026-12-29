# Brief-to-implementation traceability

| Brief line | Implementation | Evidence / test |
| --- | --- | --- |
| Register an output renderer | `register_output_renderer`; `.evidence` JSON on table/view pages | `test_output_renderer...`, `_render_evidence` |
| Explicit reader action for bounded result | Table action opens evidence page; model/baseline are POST buttons; GET never calls model | `test_post_requires_csrf...`, `test_model_action...` |
| Deterministic statistics in Python/SQL, stable labels, definitions | `build_snapshot`, `load_snapshot`, `Statistic.definition`; `docs/statistics.md` | `test_labels_statistics...`, `test_definitions...` via stats tests |
| Bounded approved model request, strict label validation | Host allow-list + HTTPS + request/response caps + prompt budget + schema + label allow-list + placeholder-only numeric output | `test_model.py`; 5 rejected drafts in evaluation |
| Display actual displayed row count and truncation notice | `Truncation` arithmetic inside one read transaction; banner on evidence page, notice on editor/preview/export | `test_truncation_counts...`, `test_evidence_page...`, browser check |
| Editable page, export with evidence/statistics | `render_commentary_page` + `static/commentary.js`; approve gate; MD/HTML/JSON | `test_post...baseline`, browser-level Markdown/HTML/JSON checks; exports captured during development |
| Own-dataset import | `imports.py`: bounded UTF-8 CSV parser, separate plugin-owned SQLite store/manifest, landing upload form, imported evidence/generate routes | `tests/test_imports.py`, `tests/test_workflow.py` |
| Reader-selectable analysis range | Evidence-page range panel with numeric input, all-rows link within `max_limit`, configured-cap message | `test_analysis_range...`, `test_range_never_offers...` |
| Visible generation progress | `evidence-ui.js`: overlay spinner, elapsed timer, distinct model/template messages, disabled submit buttons | `test_static_assets...`, browser check |
| Clear dataset/method/model identity | Report context cards; separate AI-generated and fixed-template colours, badges and paper labels; model name shown | `test_report_opens...`, `test_csv_upload...`, browser check |
| Read-first report, fixed-height editor, sticky preview, fixed action dock | Initial read view; **Edit report** toggle; internal editor scroll; sticky preview column; fixed dock for edit/approve/regenerate/export | `test_report_opens...`, browser check |
| Warn before regeneration overwrites manual edits | Dirty/approved state in `commentary.js`; confirmation text before regeneration; approval revoked on edit | `test_static_assets...`, browser check |
| Tests over fixtures: empty, truncated, hostile; offline | `tests/` uses in-memory snapshots/mock transport; fixture DB includes empty/hostile; HTML escaping/CSRF/read-only tests; CSV upload/range/report-UI tests | `75 passed`; see `docs/testing.md` |
| 20-case comparison vs statistics-only baseline; report where baseline wins | `evaluation/cases.py` (20), `run_evaluation.py`, captured outputs, reviews | `evaluation/REPORT.md`: Qwen2.5 baseline18/model1/tie1; Qwen3.5 baseline6/model13/tie1 |
| Team workflow: rotating pairs, PR review, stand-ups and meeting logs | Process guide and reusable templates | `CONTRIBUTING.md`, meeting log template, `docs/work-logs/TEMPLATE.md`, PR template |
