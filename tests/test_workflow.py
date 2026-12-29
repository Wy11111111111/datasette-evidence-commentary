from __future__ import annotations

import asyncio
import hashlib
import json
import re
import shutil
import sqlite3
import uuid
from pathlib import Path

import pytest
from datasette.app import Datasette
from datasette.utils.testing import TestClient as DSClient

from datasette_evidence_commentary.config import (
    PLUGIN_NAME,
    ConfigurationError,
    Settings,
)
from datasette_evidence_commentary.model import OllamaClient


ROOT = Path(__file__).resolve().parents[1]
IMPORT_SCRATCH = ROOT / "_work" / "test-imports"
EVIDENCE_PAGE = "/-/evidence-commentary/feedback/feedback"
GENERATE_PAGE = EVIDENCE_PAGE + "/generate"
BOUNDARY = "----evidence-commentary-test-boundary"


class SyncDatasette:
    def __init__(self, wrapped):
        self.raw = wrapped
        self.client = DSClient(wrapped)

    def __getattr__(self, name):
        return getattr(self.raw, name)


@pytest.fixture
def instance_factory(demo_db):
    created: list[tuple[Datasette, Path]] = []

    def make(overrides: dict | None = None):
        run_dir = IMPORT_SCRATCH / uuid.uuid4().hex
        import_dir = run_dir / "imports"
        import_dir.mkdir(parents=True)
        config = {
            "default_limit": 50,
            "max_limit": 500,
            "model_name": "workflow-model",
            "max_import_bytes": 1000,
            "max_import_rows": 3,
            "max_import_columns": 4,
            "import_dir": str(import_dir),
        }
        if overrides:
            config.update(overrides)
        instance = Datasette(
            [str(demo_db)],
            secret="workflow-test-secret",
            metadata={"plugins": {PLUGIN_NAME: config}},
        )
        asyncio.run(instance.invoke_startup())
        created.append((instance, run_dir))
        return SyncDatasette(instance), import_dir

    yield make
    for instance, run_dir in created:
        for database in instance.databases.values():
            database.close()
        shutil.rmtree(run_dir, ignore_errors=True)


@pytest.fixture
def workflow_env(instance_factory):
    return instance_factory()


def _csrf(html_text: str) -> str:
    match = re.search(
        r'<input type="hidden" name="csrftoken" value="([^"]*)">', html_text
    )
    assert match, "page did not contain a CSRF token"
    return match.group(1)


def _multipart_body(
    boundary: str, token: str | None, filename: str, data: bytes
) -> bytes:
    chunks: list[bytes] = []
    if token is not None:
        chunks.append(
            b"--"
            + boundary.encode("ascii")
            + b'\r\nContent-Disposition: form-data; name="csrftoken"\r\n\r\n'
            + token.encode("utf-8")
            + b"\r\n"
        )
    chunks.append(
        b"--"
        + boundary.encode("ascii")
        + b'\r\nContent-Disposition: form-data; name="file"; filename="'
        + filename.encode("utf-8")
        + b'"\r\nContent-Type: text/csv\r\n\r\n'
        + data
        + b"\r\n"
    )
    chunks.append(b"--" + boundary.encode("ascii") + b"--\r\n")
    return b"".join(chunks)


def _upload(ds, filename: str, data: bytes, csrf="auto"):
    landing = ds.client.get("/-/evidence-commentary")
    assert landing.status == 200
    token = _csrf(landing.text) if csrf == "auto" else csrf
    body = _multipart_body(BOUNDARY, token, filename, data)
    return ds.client.post(
        "/-/evidence-commentary/import",
        body=body,
        content_type=f"multipart/form-data; boundary={BOUNDARY}",
        cookies=landing.cookies,
        headers={"accept": "text/html"},
    )


def _import_ok(ds, filename: str, data: bytes) -> tuple[str, str]:
    response = _upload(ds, filename, data)
    assert response.status == 303, response.text[:500]
    location = response.headers["location"]
    match = re.search(r"/-/evidence-commentary/imports/([a-f0-9]{32})", location)
    assert match, location
    return match.group(1), location


CSV_BYTES = (
    "Name,Score,Code,Notes\n"
    'Alice,4.5,00123,"line, with comma"\n'
    'Bob,,X,"<script>alert(1)</script>"\n'
    ",2,00456,private-note-9f2c\n"
).encode("utf-8")


def test_landing_offers_csv_upload_and_lists_imports(workflow_env):
    ds, _ = workflow_env
    landing = ds.client.get("/-/evidence-commentary")
    assert landing.status == 200
    text = landing.text
    assert 'enctype="multipart/form-data"' in text
    assert 'name="file"' in text
    assert 'accept=".csv,text/csv"' in text
    assert "Import a CSV file" in text
    assert "No CSV files have been imported yet" in text
    for step in (
        "Choose or import data",
        "Confirm analysis range",
        "Review statistics",
        "Generate report",
        "Edit and approve",
        "Export",
    ):
        assert step in text
    assert "stored unencrypted" in text


def test_csv_upload_uses_a_separate_store_and_supports_the_whole_workflow(
    workflow_env, demo_db, monkeypatch
):
    ds, import_dir = workflow_env
    before_hash = hashlib.sha256(demo_db.read_bytes()).hexdigest()

    import_id, location = _import_ok(ds, r"C:\fakepath\scores.csv", CSV_BYTES)
    assert location.startswith(f"/-/evidence-commentary/imports/{import_id}")
    stored = sorted(path.name for path in import_dir.iterdir())
    assert stored == sorted([f"{import_id}.db", f"{import_id}.json"])
    manifest = json.loads((import_dir / f"{import_id}.json").read_text(encoding="utf-8"))
    assert manifest["file_name"] == "scores.csv"
    assert manifest["label"] == "scores.csv"
    assert manifest["rows"] == 3
    assert manifest["columns"] == ["Name", "Score", "Code", "Notes"]
    assert manifest["schema"] == "evidence-commentary-import/v1"

    conn = sqlite3.connect(import_dir / f"{import_id}.db")
    assert conn.execute("SELECT COUNT(*) FROM data").fetchone()[0] == 3
    rows = conn.execute("SELECT * FROM data ORDER BY rowid").fetchall()
    conn.close()
    assert rows[0] == ("Alice", 4.5, "00123", "line, with comma")
    assert rows[1] == ("Bob", None, "X", "<script>alert(1)</script>")
    assert rows[2] == (None, 2, "00456", "private-note-9f2c")

    assert hashlib.sha256(demo_db.read_bytes()).hexdigest() == before_hash
    assert import_id not in ds.raw.databases
    assert f"/-/evidence-commentary/feedback/{import_id}" not in ds.raw.databases

    landing = ds.client.get("/-/evidence-commentary")
    assert "scores.csv" in landing.text
    assert f"/-/evidence-commentary/imports/{import_id}" in landing.text
    assert "Your CSV import" in landing.text

    path = f"/-/evidence-commentary/imports/{import_id}"
    evidence = ds.client.get(path)
    assert evidence.status == 200
    assert "Imported dataset" in evidence.text
    assert "scores.csv" in evidence.text
    assert "Complete preview" in evidence.text
    assert "Incomplete result" not in evidence.text
    assert "All <strong>3</strong> source rows are included" in evidence.text
    assert 'id="analysis-limit"' in evidence.text
    assert f'action="{path}"' in evidence.text
    assert "Your uploaded CSV" not in evidence.text

    limited = ds.client.get(path + "?limit=1")
    assert "Incomplete result" in limited.text
    assert "Analyse all 3 rows" in limited.text
    assert f'href="{path}?limit=3"' in limited.text
    assert "currently included" in limited.text

    payload = ds.client.get(path + "?format=json").json
    assert payload["source"] == {
        "database": "Imported dataset",
        "table": "scores.csv",
    }
    assert payload["truncation"] == {
        "is_truncated": False,
        "rows_shown": 3,
        "rows_total": 3,
        "rows_omitted": 0,
    }
    assert payload["completeness_notice"].startswith("Complete preview")

    baseline = ds.client.post(
        path + "/generate",
        post_data={"mode": "baseline", "limit": "3"},
        csrftoken_from=path,
    )
    assert baseline.status == 200
    text = baseline.text
    assert '<div class="editor-layout" id="editor-layout">' in text
    assert 'class="editor-layout is-editing"' not in text
    assert 'id="editor-panel" hidden' in text
    assert 'id="edit-toggle"' in text
    assert "Edit report" in text
    assert 'id="action-dock"' in text
    assert "data-regenerate-form" in text
    assert "Current dataset" in text
    assert "Generation method" in text
    assert "Review status" in text
    assert "Imported dataset / scores.csv" in text
    assert "Fixed template (statistics-only)" in text
    assert "Model <code>workflow-model</code> not called" in text
    assert "paper-origin is-template" in text
    assert "Statistics-only · no model called" in text
    assert "Review the complete report." in text
    assert 'id="export-md" data-export="md" class="btn btn-quiet" disabled' in text
    assert f'action="/-/evidence-commentary/imports/{import_id}/generate"' in text
    assert f'href="/-/evidence-commentary/imports/{import_id}?limit=3"' in text

    captured = {}

    async def fake_generate(self, messages):
        captured["messages"] = messages
        return json.dumps(
            {
                "headline": "A quick read of {{rows.shown}} rows",
                "paragraphs": [
                    "The snapshot has {{columns.count}} columns and "
                    "{{columns.numeric}} numeric column."
                ],
                "caveats": [],
            }
        )

    monkeypatch.setattr(OllamaClient, "generate", fake_generate)
    model = ds.client.post(
        path + "/generate",
        post_data={"mode": "model", "limit": "3"},
        csrftoken_from=path,
    )
    assert model.status == 200
    assert "Ollama (AI-generated)" in model.text
    assert "Model <code>workflow-model</code>" in model.text
    assert "paper-origin is-ai" in model.text
    assert "AI-generated" in model.text
    assert "A quick read of" in model.text
    assert 'class="editor-layout is-editing"' not in model.text
    prompt = "\n".join(message["content"] for message in captured["messages"])
    for raw_cell in (
        "Alice",
        "Bob",
        "line, with comma",
        "<script>alert(1)</script>",
        "private-note-9f2c",
    ):
        assert raw_cell not in prompt
    assert "rows.shown" in prompt and "columns.numeric" in prompt
    assert hashlib.sha256(demo_db.read_bytes()).hexdigest() == before_hash


def test_upload_rejects_bad_or_oversized_files_without_storing_them(workflow_env):
    ds, import_dir = workflow_env
    cases = (
        ("notes.txt", b"a,b\n1,2\n", 400, "Only CSV files"),
        ("empty.csv", b"", 400, "empty"),
        ("broken.csv", b"a,b\n\xff\xfe", 400, "UTF-8"),
        (
            "too-many-rows.csv",
            b"a,b\n1,2\n3,4\n5,6\n7,8\n",
            413,
            "3-row import limit",
        ),
        (
            "too-many-columns.csv",
            b"a,b,c,d,e\n1,2,3,4,5\n",
            400,
            "4-column import limit",
        ),
        ("too-big.csv", b"a\n" + (b"x" * 1100) + b"\n", 413, "1,000-byte"),
    )
    for filename, data, expected_status, message in cases:
        response = _upload(ds, filename, data)
        assert response.status == expected_status, (filename, response.text[:300])
        assert message in response.text
        assert list(import_dir.iterdir()) == []

    missing_csrf = _upload(ds, "scores.csv", CSV_BYTES, csrf=None)
    assert missing_csrf.status == 403
    bad_csrf = _upload(ds, "scores.csv", CSV_BYTES, csrf="not-a-valid-token")
    assert bad_csrf.status == 403
    assert list(import_dir.iterdir()) == []

    unknown = "0" * 32
    unknown_path = f"/-/evidence-commentary/imports/{unknown}"
    assert ds.client.get(unknown_path).status == 404
    assert ds.client.get(unknown_path + "?format=json").status == 404
    generate = ds.client.post(
        unknown_path + "/generate",
        post_data={"mode": "baseline", "limit": "50"},
        csrftoken_from="/-/evidence-commentary",
    )
    assert generate.status == 404
    assert "imported dataset was not found" in generate.text


def test_empty_csv_import_skips_the_model_and_marks_the_template(workflow_env, monkeypatch):
    ds, _ = workflow_env
    import_id, _ = _import_ok(ds, "empty.csv", b"name,score\n")
    path = f"/-/evidence-commentary/imports/{import_id}"

    async def should_not_be_called(self, messages):
        raise AssertionError("the model must not be called for an empty import")

    monkeypatch.setattr(OllamaClient, "generate", should_not_be_called)
    response = ds.client.post(
        path + "/generate",
        post_data={"mode": "model", "limit": "50"},
        csrftoken_from=path,
    )
    assert response.status == 200
    text = response.text
    assert "Fixed template (model skipped)" in text
    assert "Empty result · model skipped" in text
    assert "paper-origin is-template" in text
    assert "Model <code>workflow-model</code> not called" in text
    assert 'name="mode" value="model" disabled' in text
    assert 'class="editor-layout is-editing"' not in text


def test_analysis_range_defaults_to_all_rows_and_offers_an_all_rows_link(workflow_env):
    ds, _ = workflow_env
    complete = ds.client.get(EVIDENCE_PAGE)
    assert complete.status == 200
    assert "Complete preview" in complete.text
    assert "Incomplete result" not in complete.text
    assert (
        '<input id="analysis-limit" name="limit" type="number" min="1" '
        'max="500" step="1" value="50" inputmode="numeric" required>'
    ) in complete.text
    assert "All rows included" in complete.text
    assert "Analyse all 5 rows" not in complete.text
    assert "All <strong>5</strong> source rows are included" in complete.text

    limited = ds.client.get(EVIDENCE_PAGE + "?limit=2")
    assert "Incomplete result" in limited.text
    assert 'value="2"' in limited.text
    assert "Analyse all 5 rows" in limited.text
    assert f'href="{EVIDENCE_PAGE}?limit=5"' in limited.text
    assert "<strong>2</strong> of <strong>5</strong> source rows" in limited.text

    all_rows = ds.client.get(EVIDENCE_PAGE + "?limit=5")
    assert "Complete preview" in all_rows.text
    assert "Incomplete result" not in all_rows.text


def test_range_never_offers_all_rows_beyond_the_configured_maximum(instance_factory):
    ds, _ = instance_factory({"default_limit": 2, "max_limit": 3})
    response = ds.client.get(EVIDENCE_PAGE)
    assert response.status == 200
    assert "Incomplete result" in response.text
    assert 'max="3" step="1" value="2"' in response.text
    assert "Range capped at 3 rows" in response.text
    assert "allows at most <strong>3</strong> rows" in response.text
    assert "Analyse all 5 rows" not in response.text
    clamped = ds.client.get(EVIDENCE_PAGE + "?limit=999")
    assert clamped.status == 200
    assert 'value="3"' in clamped.text
    assert "Range capped at 3 rows" in clamped.text


def test_report_opens_in_read_view_with_context_and_fixed_actions(
    workflow_env, monkeypatch
):
    ds, _ = workflow_env
    baseline = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "baseline", "limit": "3"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=3",
    )
    assert baseline.status == 200
    text = baseline.text
    assert '<div class="editor-layout" id="editor-layout">' in text
    assert 'class="editor-layout is-editing"' not in text
    assert 'id="editor-panel" hidden' in text
    assert 'aria-expanded="false" aria-controls="editor-panel">Edit report</button>' in text
    assert 'id="action-dock" role="region" aria-label="Report actions"' in text
    assert "Regenerate with Ollama" in text
    assert "Use template" in text
    assert text.count('class="regenerate-form" data-regenerate-form>') == 1
    assert text.count('id="approve-button"') == 1
    assert text.count('id="approval-state"') == 1
    assert text.count('id="export-md"') == 1
    assert "Not yet approved" in text
    assert "Fixed template (statistics-only)" in text
    assert "Model <code>workflow-model</code> not called" in text
    assert "paper-origin is-template" in text
    assert "Review the complete report." in text
    assert "Generation method" in text
    assert "Current dataset" in text

    async def fake_generate(self, messages):
        return json.dumps(
            {
                "headline": "A model draft for {{rows.shown}} rows",
                "paragraphs": ["It has {{columns.count}} columns."],
                "caveats": [],
            }
        )

    monkeypatch.setattr(OllamaClient, "generate", fake_generate)
    model = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "model", "limit": "3"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=3",
    )
    assert model.status == 200
    assert "Ollama (AI-generated)" in model.text
    assert "paper-origin is-ai" in model.text
    assert "AI-generated</span> Ollama" in model.text
    assert "Model <code>workflow-model</code>" in model.text
    assert 'id="editor-panel" hidden' in model.text


def test_static_assets_contain_loading_and_editing_behaviour():
    js = (
        ROOT
        / "src"
        / "datasette_evidence_commentary"
        / "static"
        / "commentary.js"
    ).read_text(encoding="utf-8")
    ui_js = (
        ROOT
        / "src"
        / "datasette_evidence_commentary"
        / "static"
        / "evidence-ui.js"
    ).read_text(encoding="utf-8")
    assert "editorPanel.hidden = !editing" in js
    assert "editorLayout.classList.toggle(\"is-editing\", editing)" in js
    assert "Regenerating will replace your manual edits" in js
    assert "window.confirm(warning)" in js
    assert "dirty = true" in js
    assert "contextStatus.textContent" in js
    assert "runInfo" in js
    assert "generation: runInfo()" in js
    assert "setInterval" in ui_js
    assert "Waiting for Ollama…" in ui_js
    assert "generation-elapsed" in ui_js
    assert "submitter.value" in ui_js


def test_import_and_range_settings_defaults_and_bounds():
    settings = Settings()
    assert settings.default_limit == 50
    assert settings.max_limit == 500
    assert settings.max_import_bytes == 2_000_000
    assert settings.max_import_rows == 5_000
    assert settings.max_import_columns == 100
    assert settings.import_dir == ".datasette-evidence-imports"
    for mapping in (
        {"max_limit": 2001},
        {"max_import_bytes": 10},
        {"max_import_bytes": 10_000_001},
        {"max_import_rows": 0},
        {"max_import_columns": 0},
        {"import_dir": ""},
        {"import_dir": "bad\x00path"},
    ):
        with pytest.raises(ConfigurationError):
            Settings.from_mapping(mapping)
