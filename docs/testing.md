# Testing and verification record

## Automated test suite

The committed suite is designed to run offline. No test contacts Ollama or the
internet. Ollama transport is `httpx.MockTransport`; Datasette uses in-process
temporary SQLite databases created by the fixtures.

```powershell
$env:TEMP = (Join-Path (Get-Location) '_work\tmp')
$env:TMP = $env:TEMP
$env:PYTHONIOENCODING = 'utf-8'
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -p no:tmpdir -q
```

On a normal developer machine with a usable default temp folder, plain
`python -m pytest -q` is sufficient. The two `-p no:...` switches were only a
workaround for the restricted build sandbox on this Windows host. The fixture
uses `_work/test-databases` because pytest's `tmp_path` factory could not chmod
there; that is an environment quirk, not a test requirement. On Linux CI plain
pytest with the built-in tmpdir works.

**Recorded result on 19 December 2026:** `62 passed` (Python 3.12.14,
Datasette 0.65.7, pytest 8.3.5, Windows). Total runtime about 20 seconds.

## What the tests cover

| File | Main assertions |
| --- | --- |
| `tests/test_evidence.py` | deterministic IDs/labels; non-null/distinct/min/max/mean/median; NULL and mixed type; empty; truncation arithmetic and notice; BLOB/long text/control characters; locale-independent formatting; limit parsing; read-only file unchanged; views/case-insensitive names; table-name injection rejected; timeout path |
| `tests/test_model.py` | prompt contains no raw rows or raw figures; prompt/serialized request caps; allow-list equals sent labels; strict draft JSON/types/counts/lengths; Unicode numeric characters rejected; HTML-like text rejected; duplicate keys and non-finite JSON rejected; unknown/malformed label rejected; bracket syntax normalised; baseline passes same placeholder check; Ollama envelope validation; async client request shape/size cap/timeout/transport error/oversize; endpoint allow-list; settings bounds |
| `tests/test_plugin.py` | menu/table action; `.evidence` renderer for table/view and not row; evidence page counts/definitions/actions/headers; limit errors; hostile HTML escaped; CSRF failure and accepted form token; baseline action; model action with mocked accepted/rejected/unavailable output; empty skips model; file hash unchanged across routes; configured limits/model name; permission denial; invalid mode/method |

## Browser-level verification (development)

A real headless Chrome 158 session was driven over the DevTools protocol against
the running demo server. It verified:

- baseline form POST through the real CSRF-protected browser flow;
- the initial draft validates, exports start disabled and approval is not
  automatic;
- editing to include a literal `7` or HTML-like `<img ...>` marks it invalid,
  disables approval/exports, and does not update the reader preview with the
  invalid wording;
- placeholder insertion at the caret of the active field;
- explicit approval unlocks export and a later edit revokes approval;
- Markdown, standalone HTML and JSON downloads all contain the approved edited
  wording, the automatic truncation notice, cited statistics and the complete
  statistic set; no unresolved placeholders remain in displayed/exported prose;
- no uncaught browser exceptions.

The browser-driver script was an ad-hoc check under the temporary work folder, not
a committed dependency. The product code it exercised is the same served by
the demo. Screenshots from those checks are in `docs/screenshots/`.

## Live Ollama verification (development)

- `ollama serve` on `127.0.0.1:11434`, Ollama 0.5.7, `qwen2.5:7b` installed.
- The actual demo table was submitted through the plugin's HTTP endpoint with
  CSRF. After the final prompt/validator revision it returned HTTP 200 and an
  editable accepted draft in about six seconds.
- The 20-case evaluation was then run against that same daemon. Exact raw
  outputs, accepted/rejected status and timing are committed under
  `evaluation/results/qwen2.5-7b/`.
- The local `deepseek-r1:7b` install failed to load (blob read error) and was not
  used. The evaluated model is the installed `qwen2.5:7b`.
- **Follow-up Qwen 3.5 4B:** Ollama 0.5.7 refused the tag with HTTP 412
  "requires a newer version of Ollama". Portable Ollama 0.40.24 was downloaded
  from its official GitHub release, SHA-256 checked, and run on loopback with a
  workspace-local model store. `qwen3.5:4b` (ID `d8b0f5e9760c`, 3.3 GB,
  Q4_K_M, reported 4.2B parameters) was pulled and `ollama show` listed
  thinking support. With model-default thinking the probe hit a 180-second
  timeout; with `"think": false` a probe returned accepted JSON in 4.58 s.
  An eight-paragraph pass accepted 18 / 19; the final run
  (`--think false --max-paragraphs 16`) accepted 19 / 19 non-empty cases in
  4.57 s mean latency. The same metadata profile was served through the real
  Datasette route on the eight-column demo: HTTP 200, 10 paragraphs, 9.82 s,
  origin shown as Ollama draft and automatic completeness notice present. A
  probe/runner option is committed; the portable runtime and multi-GB model
  store are local tooling, not repository content.

## Reproduce a clean offline verification

```powershell
.\.venv\Scripts\python.exe scripts\seed_demo.py
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider -q
```

No model server is needed for those two commands. To test the model action,
start Ollama first; to reproduce the recorded evaluation, run the commands in
[evaluation/REPORT.md](../evaluation/REPORT.md).
