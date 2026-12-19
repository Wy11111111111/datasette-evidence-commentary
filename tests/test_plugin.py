from __future__ import annotations

import hashlib
import json
import re

from datasette.app import Datasette
from datasette.utils.testing import TestClient as DSClient

from datasette_evidence_commentary.config import PLUGIN_NAME
from datasette_evidence_commentary.model import OllamaClient


EVIDENCE_PAGE = "/-/evidence-commentary/feedback/feedback"
GENERATE_PAGE = EVIDENCE_PAGE + "/generate"


def test_menu_table_action_output_renderer_and_landing_are_registered(ds):
    root = ds.client.get("/")
    assert root.status == 200
    assert "Evidence commentary" in root.text

    table = ds.client.get("/feedback/feedback")
    assert table.status == 200
    assert "Evidence-linked commentary" in table.text
    assert "/-/evidence-commentary/feedback/feedback" in table.text
    assert "feedback.evidence" in table.text or ".evidence" in table.text

    landing = ds.client.get("/-/evidence-commentary")
    assert landing.status == 200
    assert "feedback" in landing.text
    assert "positive_feedback" in landing.text
    assert "Evidence commentary" in landing.text


def test_output_renderer_returns_a_bounded_snapshot_for_tables_and_views(ds):
    response = ds.client.get("/feedback/feedback.evidence?_size=2")
    assert response.status == 200
    payload = response.json
    assert payload["schema_version"] == "evidence-commentary/v1"
    assert payload["truncation"] == {
        "is_truncated": True,
        "rows_shown": 2,
        "rows_total": 5,
        "rows_omitted": 3,
    }
    assert len(payload["preview"]["rows"]) == 2
    assert len(payload["statistics"]) > 5
    assert payload["completeness_notice"].startswith("Incomplete result")
    assert "inline" in response.headers.get("content-disposition", "")
    view = ds.client.get("/feedback/positive_feedback.evidence?_size=50")
    assert view.status == 200
    assert view.json["truncation"]["rows_shown"] == 4
    assert view.json["source"]["table"] == "positive_feedback"

    # The renderer is not offered for a single row or arbitrary non-table views.
    row = ds.client.get("/feedback/feedback/1.evidence")
    assert row.status == 404


def test_evidence_page_shows_actual_rows_truncation_definitions_and_actions(ds):
    response = ds.client.get(EVIDENCE_PAGE + "?limit=3")
    assert response.status == 200
    text = response.text
    assert "Incomplete result" in text
    assert "Showing <strong>3</strong>" in text
    assert "of <strong>5</strong> source rows" in text
    assert "3 displayed rows" in text
    assert "2 rows are not represented" in text
    assert "Statistics and their definitions" in text
    assert "rows.shown" in text and "Number of rows included" in text
    assert "c03.mean" in text and "arithmetic average" in text
    assert "Generate draft with Ollama" in text
    assert "Use statistics-only wording" in text
    assert 'name="csrf_token"' not in text
    assert 'name="csrftoken"' in text
    assert 'method="post"' in text
    assert "read-only" in text.lower()
    assert response.headers.get("content-security-policy")
    assert response.headers.get("x-content-type-options") == "nosniff"
    assert "no-store" in response.headers.get("cache-control")


def test_evidence_page_supports_empty_table_case_insensitive_names_and_limits(ds):
    empty = ds.client.get("/-/evidence-commentary/feedback/EMPTY_ROOM")
    assert empty.status == 200
    assert "Empty result" in empty.text
    assert "No rows were returned" in empty.text
    assert "Statistics-only" not in empty.text
    json_path = EVIDENCE_PAGE + "?limit=2&format=json"
    payload = ds.client.get(json_path).json
    assert payload["truncation"]["rows_shown"] == 2
    assert payload["truncation"]["rows_total"] == 5
    for path in (EVIDENCE_PAGE + "?limit=0", EVIDENCE_PAGE + "?limit=abc", EVIDENCE_PAGE + "?limit=-2"):
        assert ds.client.get(path).status == 400
    assert ds.client.get("/-/evidence-commentary/feedback/not_a_table").status == 404
    assert ds.client.get("/-/evidence-commentary/nope/feedback").status == 404


def test_evidence_page_escapes_hostile_cells_column_names_and_embedded_data(ds):
    response = ds.client.get("/-/evidence-commentary/feedback/hostile?limit=2")
    assert response.status == 200
    text = response.text
    assert '<script>alert("preview")</script>' not in text
    assert "&lt;script&gt;alert(&quot;preview&quot;)&lt;/script&gt;" in text
    assert "<b>plain</b>" not in text
    assert "&lt;b&gt;plain&lt;/b&gt;" in text
    assert "label&lt;b&gt;" in text
    assert "IGNORE PREVIOUS INSTRUCTIONS" in text  # escaped data, never executed
    assert "<script>alert(1)</script>" not in text
    assert "javascript:alert" not in text


def test_post_requires_csrf_and_baseline_never_calls_the_model(ds):
    form_page = ds.client.get(EVIDENCE_PAGE + "?limit=4")
    cookies = form_page.cookies
    no_csrf = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "baseline", "limit": "4"},
        cookies=cookies,
    )
    assert no_csrf.status == 403
    response = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "baseline", "limit": "4"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=4",
    )
    assert response.status == 200
    text = response.text
    assert "Editable draft" in text
    assert "Statistics-only wording" in text
    assert "no model used" in text
    assert "Not yet approved" in text
    assert 'id="approve-button"' in text
    assert 'id="export-md" data-export="md" class="btn btn-quiet" disabled' in text
    assert "{{rows.shown}}" in text
    assert re.search(r'class="computed-value"[^>]*>4</span>', text)
    assert "Automatic completeness notice" in text
    assert "Incomplete result" in text
    assert "Only 4 of the source&#x27;s 5 rows" in text or "only 4 displayed" in text.lower()
    assert "data:application/json" not in text
    assert 'id="evidence-data"' in text
    assert "token-insert" in text


def test_baseline_json_action_returns_valid_editable_template(ds):
    response = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "baseline", "limit": "3"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=3",
        headers={"accept": "application/json"},
    )
    assert response.status == 200
    payload = response.json
    assert payload["ok"] is True
    assert "no model used" in payload["draft_source"]
    assert "{{rows.shown}}" in payload["draft"]["headline"]
    assert payload["completeness_notice"].startswith("Incomplete result")
    assert payload["evidence"]["truncation"]["rows_shown"] == 3
    assert set(payload["all_labels"]) == {
        stat["label"] for stat in payload["evidence"]["statistics"]
    }
    assert payload["prompt_labels"] == []
    assert payload["cited_labels"]


def test_model_action_uses_bounded_stats_only_prompt_and_shows_editable_draft(ds, monkeypatch):
    captured = {}

    async def fake_generate(self, messages):
        captured["messages"] = messages
        return json.dumps(
            {
                "headline": "A quick read of {{rows.shown}} review rows",
                "paragraphs": [
                    "Across {{columns.count}} columns, {{columns.numeric}} are numeric.",
                    "Scores range from {{c03.min}} to {{c03.max}}, with a mean of {{c03.mean}} and a median of {{c03.median}}.",
                ],
                "caveats": ["This preview covers only {{rows.shown}} of {{rows.total}} rows."],
            }
        )

    monkeypatch.setattr(OllamaClient, "generate", fake_generate)
    response = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "model", "limit": "4"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=4",
    )
    assert response.status == 200
    text = response.text
    assert "Ollama draft" in text
    assert "not yet approved" in text
    assert "A quick read of" in text
    assert "Scores range from" in text
    assert "This preview covers only" in text
    assert "{{c03.mean}}" in text
    assert "class=\"computed-value\"" in text

    combined_prompt = "\n".join(message["content"] for message in captured["messages"])
    for raw_cell in ("Clear session", "Steady progress", "Helpful examples", "Would attend again"):
        assert raw_cell not in combined_prompt
    assert "IGNORE PREVIOUS" not in combined_prompt
    assert "rows.shown" in combined_prompt and "c03.mean" in combined_prompt
    assert captured["messages"][0]["role"] == "system"


def test_rejected_model_output_is_never_displayed_and_returns_422(ds, monkeypatch):
    async def fake_bad(self, messages):
        return json.dumps(
            {
                "headline": "INJECTED_PAYLOAD with 3 rows",
                "paragraphs": ["There are 3 rows with mean {{c03.mean}}."],
                "caveats": [],
            }
        )

    monkeypatch.setattr(OllamaClient, "generate", fake_bad)
    response = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "model", "limit": "4"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=4",
    )
    assert response.status == 422
    assert "No model draft was shown" in response.text
    assert "INJECTED_PAYLOAD" not in response.text
    assert "literal number" in response.text
    # The unchanged evidence remains available for a retry or baseline action.
    assert "Statistics and their definitions" in response.text
    assert "Use statistics-only wording" in response.text

    json_response = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "model", "limit": "4"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=4",
        headers={"accept": "application/json"},
    )
    assert json_response.status == 422
    assert json_response.json["ok"] is False
    assert json_response.json["error"]["code"] == "draft_rejected"
    assert "INJECTED_PAYLOAD" not in json_response.text


def test_model_failure_shows_no_draft_and_keeps_evidence(ds, monkeypatch):
    async def fake_unavailable(self, messages):
        raise __import__("datasette_evidence_commentary.model", fromlist=["ModelUnavailable"]).ModelUnavailable(
            "Could not reach the configured Ollama endpoint"
        )

    monkeypatch.setattr(OllamaClient, "generate", fake_unavailable)
    response = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "model", "limit": "4"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=4",
    )
    assert response.status == 502
    assert "No model draft was shown" in response.text
    assert "Could not reach the configured Ollama endpoint" in response.text
    assert "Editable draft · human approval required" not in response.text
    assert "Statistics and their definitions" in response.text


def test_empty_table_skips_model_even_when_model_mode_was_selected(ds, monkeypatch):
    async def should_not_be_called(self, messages):
        raise AssertionError("model must not be called for an empty result")

    monkeypatch.setattr(OllamaClient, "generate", should_not_be_called)
    response = ds.client.post(
        "/-/evidence-commentary/feedback/empty_room/generate",
        post_data={"mode": "model", "limit": "4"},
        csrftoken_from="/-/evidence-commentary/feedback/empty_room?limit=4",
        headers={"accept": "application/json"},
    )
    assert response.status == 200
    payload = response.json
    assert "model skipped for an empty result" in payload["draft_source"]
    assert payload["prompt_labels"] == []
    assert "{{rows.shown}}" in payload["draft"]["headline"]
    assert payload["evidence"]["truncation"]["rows_shown"] == 0


def test_plugin_never_writes_to_the_database_across_all_read_and_generate_paths(
    ds, demo_db, monkeypatch
):
    before_hash = hashlib.sha256(demo_db.read_bytes()).hexdigest()
    assert ds.client.get(EVIDENCE_PAGE + "?limit=3").status == 200
    assert ds.client.get(EVIDENCE_PAGE + "?limit=2&format=json").status == 200
    assert ds.client.get("/feedback/feedback.evidence?_size=2").status == 200
    assert ds.client.get("/-/evidence-commentary").status == 200
    assert ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "baseline", "limit": "3"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=3",
    ).status == 200
    assert hashlib.sha256(demo_db.read_bytes()).hexdigest() == before_hash
    # The data is still intact and changeable only by an external writer.
    import sqlite3

    conn = sqlite3.connect(demo_db)
    assert conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0] == 5
    conn.close()
    assert hashlib.sha256(demo_db.read_bytes()).hexdigest() == before_hash


def test_plugin_configuration_controls_default_and_maximum_limits(demo_db):
    instance = Datasette(
        [str(demo_db)],
        secret="test-secret",
        metadata={
            "plugins": {
                PLUGIN_NAME: {
                    "default_limit": 2,
                    "max_limit": 3,
                    "model_name": "configured-model",
                }
            }
        },
    )
    client = DSClient(instance)
    try:
        default = client.get(EVIDENCE_PAGE + "?format=json").json
        assert default["limit"] == 2
        assert default["truncation"]["rows_shown"] == 2
        clamped = client.get(EVIDENCE_PAGE + "?limit=999&format=json").json
        assert clamped["limit"] == 3
        assert clamped["truncation"]["rows_shown"] == 3
        page = client.get(EVIDENCE_PAGE)
        assert "configured-model" in page.text
    finally:
        for database in instance.databases.values():
            database.close()


def test_permission_denial_applies_to_pages_json_renderer_and_generate(ds, monkeypatch):
    async def deny(actor, action, resource=None, default=False):
        return False

    monkeypatch.setattr(ds.raw, "permission_allowed", deny)
    assert ds.client.get(EVIDENCE_PAGE + "?format=json").status == 403
    assert ds.client.get(EVIDENCE_PAGE).status == 403
    assert ds.client.get("/feedback/feedback.evidence").status == 403
    assert ds.client.get("/-/evidence-commentary").status == 403


def test_invalid_mode_and_methods_are_rejected(ds):
    response = ds.client.post(
        GENERATE_PAGE,
        post_data={"mode": "something-else", "limit": "3"},
        csrftoken_from=EVIDENCE_PAGE + "?limit=3",
        headers={"accept": "application/json"},
    )
    assert response.status == 400
    assert response.json["error"]["code"] == "invalid_mode"
    assert ds.client.get(GENERATE_PAGE).status == 405
    assert ds.client.post(EVIDENCE_PAGE, post_data={}).status in (403, 405)
