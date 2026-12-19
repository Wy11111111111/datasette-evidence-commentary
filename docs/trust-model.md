# Trust model and design notes

## What the reader is promised

1. Every number shown in commentary is computed by this application.
2. The explanation is editable and requires a reader's explicit approval before
   export.
3. The plugin never writes to the source SQLite database.

These are product invariants, not claims that a language model is truthful.
The evaluation shows a real local model can still attach false or unsupported
meaning to correctly substituted figures. Human review is therefore part of the
trust boundary, not decorative UI.

## Data flow

```text
SQLite file
  │  fresh read-only connection, PRAGMA query_only=ON, one transaction
  ▼
immutable EvidenceSnapshot ──────────────► HTML preview + stat cards + `.evidence` JSON
  │  labels, definitions, safe column names, placeholder handles only
  ▼
bounded Ollama /api/chat request
  │  untrusted JSON envelope/content
  ▼
strict envelope + draft validation ──reject──► no model wording shown; baseline remains available
  │ accepted
  ▼
editable placeholder draft (never auto-approved)
  │ browser validates again, reader edits, reader clicks Approve
  ▼
Markdown / HTML / JSON export = approved wording + automatic notice + full evidence
```

## Controls and failure behaviour

| Risk | Control | Where |
| --- | --- | --- |
| Reader-visible number invented or rounded by a model | Model gets placeholder handles, not raw figures; literal numeric characters rejected in every narrative field; only listed labels allowed; only application `display` values substituted | `model.py`, `commentary.js`, `render.py` |
| Model returns a different JSON shape | Ollama `format` JSON schema for exact keys; duplicate-key JSON parser; exact top-level keys; types/length/count checks | `_response_schema`, `validate_draft` |
| Model turns a missing/extra label into fake evidence | `allowed_labels` is the exact set actually packed into the request; an over-budget statistic is omitted from both prompt and allow-list | `prepare_model_request`, `validate_draft` |
| Prompt injection in row data | Raw rows never sent to the model; only statistics, definitions, safe column names. HTML-like angle brackets rejected in draft. | `prepare_model_request`, `_check_text` |
| Prompt injection or XSS through column name/definition | Escaped in HTML; embedded JSON escapes `<`, `>`, `&`, line separators; rendered via `textContent`/DOM nodes; no `innerHTML` for untrusted text | `render.py`, `commentary.js` |
| Stored XSS in preview or export | Server preview and export build escaped text/spans; reader preview updates via DOM text nodes; exported HTML escapes before wrapping computed values | `render.py`, `buildHtml` |
| CSV/HTML formula injection | No CSV export exists. Exported JSON is machine-readable; HTML escapes values; Markdown escapes markup characters and table delimiters. | `commentary.js` |
| SQL injection through table/column names | No reader SQL. Table name matched against `sqlite_master` using a bound parameter, canonicalised, then identifier-quoted by doubling `"`; only `SELECT COUNT(*)` and `SELECT * ... LIMIT ?` run. Column names only used for labels/display/definitions. | `evidence.py` |
| Plugin mutating the DB | Private file connection with `mode=ro`/`immutable=1`, `PRAGMA query_only=ON`, explicit read queries, no write API call. Tests hash the file before/after every route. | `load_snapshot`, `tests/test_plugin.py` |
| Huge result / memory exhaustion | Result bound clamped to config `max_limit`; default 25, max 50; preview cells shortened for display; SQLite progress handler enforces read deadline. | `load_snapshot`, `build_snapshot` |
| Very large model payload/response | `max_prompt_chars`, `max_request_bytes`, `max_response_bytes`, streaming byte counter, `num_predict`, HTTP timeout. Stats that do not fit are not included or allowed. | `config.py`, `model.py` |
| SSRF / arbitrary endpoint | Endpoint comes only from admin plugin config. Host allow-list, HTTPS required for non-loopback, no credentials/query/fragment in URL, path must end `/api/chat`, redirects disabled, environment proxies ignored. | `validate_endpoint`, `OllamaClient` |
| CSRF on model request | Datasette's `asgi-csrf` middleware protects POSTs when the browser has the cookie; every form includes the signed token. GET never triggers model generation. | `render.py`, `tests/test_plugin.py` |
| Unauthorised table data | `view-instance` and `view-table` permissions are checked on HTML, JSON, renderer and generate routes. | `_allowed` |
| Invalid model output becomes final | No auto-approval. Export locked until explicit approve; further edits revoke approval; invalid drafts keep only last valid reader preview. | `commentary.js` |
| Truncation hidden or edited away | Counts computed inside one read transaction; warning appears on evidence page, editor, reader preview and every export. Notice is generated from snapshot and has no editable field. | `completeness_notice`, `render.py` |

## Deliberate scope choices

- **No raw numeric values to the model.** Each `statistics[].value` in the prompt
  is a placeholder handle such as `[c04.mean]`. This reduces copying/rounding and
  lets a small local model produce a valid draft, but it cannot reason about
  magnitude, outliers or whether a mean is above a median. The evaluation record
  this cost explicitly. A later change could expose values to a stronger model;
  validation already permits only placeholder figures in the response.
- **No persistent save of edited text.** The editable page lives in the browser;
  approved exports contain the evidence needed to audit the wording. Saving to
  an application table would be a separate feature and would need its own
  read/write separation so the source DB remains untouched.
- **Browser approval is not authentication or non-repudiation.** It is a
  deliberate human action in the current page session, reflected in exported
  JSON as `approved_in_browser`. There is no user identity, signature or server
  audit log. The team should not describe it as a legal approval record.
- **File-backed databases only.** A private `:memory:` SQLite database cannot be
  reopened read-only by another connection, so previews are refused safely.
- **One Ollama-envelope endpoint only.** The client expects non-streaming
  `/api/chat` with `message.content` and `done: true`. It is not a general
  provider abstraction. No API-key handling is included.
- **The model is untrusted data, not an authority.** Evaluation found unsupported
  completeness warnings, confusion between flags and measured durations, and
  numeric-ID misinterpretation. The baseline remains visible and recommended for
  complete results on the tested model.

## Edge cases checked by tests

- Empty result, missing values, all-NULL column, mixed-type numeric-looking text,
  constants, negative values, tiny rates, wide tables, long text and BLOBs.
- Literal digits in ASCII, fullwidth and Arabic-Indic forms; Roman numerals and
  superscripts as Unicode numeric categories.
- Unknown labels, malformed placeholders, HTML-like angle brackets, duplicate
  JSON keys, wrong types, extra keys, empty fields, excessive paragraphs/length,
  code fences, non-finite JSON constants.
- Table names containing quotes and a `DROP TABLE` attempt; stored XSS-like and
  prompt-injection-like cell text; permission denial; missing CSRF token.
- Read-only database bytes unchanged after HTML, JSON, renderer, baseline and
  model-route use; existing rows still intact.
