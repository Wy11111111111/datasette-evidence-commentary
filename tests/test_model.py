from __future__ import annotations

import asyncio
import json

import httpx
import pytest

from datasette_evidence_commentary.baseline import baseline_draft
from datasette_evidence_commentary.config import ConfigurationError, Settings, validate_endpoint
from datasette_evidence_commentary.evidence import build_snapshot
from datasette_evidence_commentary.model import (
    Draft,
    ModelConfigurationError,
    ModelDraftRejected,
    ModelResponseTooLarge,
    ModelTimeout,
    ModelUnavailable,
    OllamaClient,
    TOKEN_RE,
    _response_schema,
    cited_labels,
    extract_ollama_content,
    prepare_model_request,
    strict_json_loads,
    validate_draft,
)


def make_snapshot(columns=("team", "score", "comment"), rows=None, total=None, limit=25):
    if rows is None:
        rows = [
            ("North", 4.5, "PROMPT_INJECTION_CELL_DO_NOT_SEND"),
            ("South", 3.0, "another private row value"),
            ("East", 5.0, None),
        ]
    return build_snapshot(
        database="private-database-name",
        table="private-table-name",
        limit=limit,
        columns=columns,
        rows=rows,
        rows_total=len(rows) if total is None else total,
        generated_at="2026-12-19T00:00:00+00:00",
    )


def valid_draft_json(**overrides):
    payload = {
        "headline": "A compact look at {{rows.shown}} displayed rows",
        "paragraphs": [
            "The preview covers {{columns.count}} columns and {{columns.numeric}} numeric column.",
            "For the numeric column, the mean is {{c02.mean}} and the median is {{c02.median}}.",
        ],
        "caveats": [],
    }
    payload.update(overrides)
    return json.dumps(payload, ensure_ascii=False)


def test_prompt_is_stats_only_bounded_and_never_contains_raw_rows():
    snapshot = make_snapshot()
    settings = Settings(max_prompt_chars=6000, max_request_bytes=24000)
    package = prepare_model_request(snapshot, settings)
    combined = "\n".join(message["content"] for message in package.messages)
    assert "PROMPT_INJECTION_CELL_DO_NOT_SEND" not in combined
    assert "another private row value" not in combined
    assert "private-database-name" not in combined
    assert "private-table-name" not in combined
    assert "[rows.shown]" in package.messages[0]["content"]
    assert all(label in combined for label in package.statistics_sent)
    assert package.allowed_labels == frozenset(package.statistics_sent)
    assert package.allowed_labels.issubset(snapshot.labels)
    assert {"rows.shown", "rows.total", "rows.omitted", "columns.count", "columns.numeric"}.issubset(
        package.allowed_labels
    )
    body = json.dumps(
        {
            "model": settings.model_name,
            "messages": list(package.messages),
            "stream": False,
            "format": _response_schema(),
            "options": {"temperature": 0, "num_predict": settings.num_predict},
        },
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")
    assert len(body) <= settings.max_request_bytes
    assert sum(len(message["content"]) for message in package.messages) <= settings.max_prompt_chars


def test_prompt_budget_drops_later_statistics_instead_of_breaking_the_limit():
    snapshot = make_snapshot()
    settings = Settings(max_prompt_chars=5500, max_request_bytes=18000)
    package = prepare_model_request(snapshot, settings)
    assert package.statistics_sent[0] == "rows.shown"
    assert len(package.statistics_sent) < len(snapshot.statistics)
    assert sum(len(message["content"]) for message in package.messages) <= 5500
    # Dropped labels cannot be cited: validation uses only what was sent.
    dropped = sorted(snapshot.labels - package.allowed_labels)
    assert dropped
    with pytest.raises(ModelDraftRejected):
        validate_draft(
            valid_draft_json(paragraphs=["The mean is {{" + dropped[0] + "}}."]),
            allowed_labels=package.allowed_labels,
            settings=settings,
        )


def test_prompt_contains_placeholder_handles_instead_of_raw_numeric_values():
    snapshot = make_snapshot()
    settings = Settings(max_prompt_chars=40000, max_request_bytes=80000)
    package = prepare_model_request(snapshot, settings)
    user_content = package.messages[-1]["content"]
    serialised = user_content.split("DATA_BEGIN\n", 1)[1].rsplit("\nDATA_END", 1)[0]
    user_payload = json.loads(serialised)
    labels = {stat["label"] for stat in user_payload["statistics"]}
    assert labels == set(package.statistics_sent)
    # Each value field is a placeholder handle, not a numeral.  The model is
    # asked to arrange evidence rather than to copy or round numeric values.
    assert all(
        stat["value"] == "[" + stat["label"] + "]"
        for stat in user_payload["statistics"]
    )
    assert not any(
        isinstance(stat["value"], (int, float))
        for stat in user_payload["statistics"]
    )
    assert "PROMPT_INJECTION_CELL_DO_NOT_SEND" not in package.messages[-1]["content"]


def test_validate_accepts_placeholders_and_returns_an_immutable_draft():
    snapshot = make_snapshot()
    settings = Settings()
    draft = validate_draft(
        valid_draft_json(),
        allowed_labels=snapshot.labels,
        settings=settings,
    )
    assert isinstance(draft, Draft)
    assert draft.headline == "A compact look at {{rows.shown}} displayed rows"
    assert len(draft.paragraphs) == 2
    assert draft.caveats == ()
    assert cited_labels(draft) == ("rows.shown", "columns.count", "columns.numeric", "c02.mean", "c02.median")
    serialised = draft.as_dict()
    assert serialised["paragraphs"][1].startswith("For the numeric column")
    with pytest.raises(Exception):
        draft.headline = "changed"  # type: ignore[misc]


def test_validate_accepts_model_bracket_placeholders_and_normalises_them():
    snapshot = make_snapshot()
    draft = validate_draft(
        valid_draft_json(
            headline="A compact look at [rows.shown] displayed rows",
            paragraphs=[
                "Scores average [c02.mean], with [c02.median] as the median.",
            ],
        ),
        allowed_labels=snapshot.labels,
        settings=Settings(),
    )
    assert draft.headline == "A compact look at {{rows.shown}} displayed rows"
    assert draft.paragraphs == ("Scores average {{c02.mean}}, with {{c02.median}} as the median.",)
    with pytest.raises(ModelDraftRejected, match="not in the approved request"):
        validate_draft(
            valid_draft_json(paragraphs=["A value is [made.up] here."]),
            allowed_labels=snapshot.labels,
            settings=Settings(),
        )


@pytest.mark.parametrize(
    "raw",
    [
        "There are 3 rows.",
        "There are ３ rows.",  # fullwidth digit
        "There are ٣ rows.",  # Arabic-Indic digit
        "There are 3.5 rows.",
        "There are Ⅳ rows.",  # Unicode numeric character
        "There is ² rows.",
    ],
)
def test_validate_rejects_literal_numeric_characters(raw):
    with pytest.raises(ModelDraftRejected, match="literal number|literal numeric|number"):
        validate_draft(
            valid_draft_json(paragraphs=[raw]),
            allowed_labels=make_snapshot().labels,
            settings=Settings(),
        )


@pytest.mark.parametrize(
    "bad_field, pattern",
    [
        ("headline", "<b>Unsafe</b> {{rows.shown}}"),
        ("headline", "{{made.up}} rows"),
        ("headline", "{{rows.shown} malformed"),
        ("headline", "{{ rows.shown }} spaced label"),
        ("headline", "Rows {{rows.shown}}\u200b"),
        ("paragraphs", ["{{rows.shown}} " + "x" * 500]),
        ("paragraphs", []),
        ("paragraphs", ["{{rows.shown}}"] * 6),
        ("caveats", ["{{rows.shown}}"] * 3),
    ],
)
def test_validate_rejects_bad_fields(bad_field, pattern):
    kwargs = {bad_field: pattern}
    with pytest.raises(ModelDraftRejected):
        validate_draft(
            valid_draft_json(**kwargs),
            allowed_labels=make_snapshot().labels,
            settings=Settings(),
        )


def test_validate_rejects_wrong_types_missing_keys_extra_keys_and_no_citations():
    snapshot = make_snapshot()
    settings = Settings()
    raw = json.loads(valid_draft_json())
    for mutator in (
        lambda d: d.pop("caveats"),
        lambda d: d.update(extra="not allowed"),
        lambda d: d.update(headline=["not", "a", "string"]),
        lambda d: d.update(paragraphs="not a list"),
        lambda d: d.update(caveats="not a list"),
        lambda d: d.update(headline="plain", paragraphs=["plain"], caveats=[]),
    ):
        candidate = json.loads(json.dumps(raw))
        mutator(candidate)
        with pytest.raises(ModelDraftRejected):
            validate_draft(json.dumps(candidate), allowed_labels=snapshot.labels, settings=settings)


def test_validate_requires_at_least_one_placeholder_across_all_fields():
    with pytest.raises(ModelDraftRejected, match="cites no computed"):
        validate_draft(
            json.dumps(
                {
                    "headline": "A plain headline",
                    "paragraphs": ["A plain paragraph with no figures."],
                    "caveats": [],
                }
            ),
            allowed_labels=make_snapshot().labels,
            settings=Settings(),
        )


def test_validate_rejects_duplicate_keys_and_code_fences():
    snapshot = make_snapshot()
    duplicate = '{"headline": "{{rows.shown}} one", "headline": "{{rows.shown}} two", "paragraphs": ["{{rows.shown}}"], "caveats": []}'
    with pytest.raises(ModelDraftRejected):
        validate_draft(duplicate, allowed_labels=snapshot.labels, settings=Settings())
    fenced = "```json\n" + valid_draft_json() + "\n```"
    with pytest.raises(ModelDraftRejected, match="code fences"):
        validate_draft(fenced, allowed_labels=snapshot.labels, settings=Settings())
    with pytest.raises(ModelDraftRejected):
        validate_draft("{}", allowed_labels=snapshot.labels, settings=Settings())
    with pytest.raises(ModelDraftRejected):
        validate_draft("not json", allowed_labels=snapshot.labels, settings=Settings())


def test_unicode_text_and_spacing_are_normalised_without_losing_placeholders():
    draft = validate_draft(
        json.dumps(
            {
                "headline": "  本页展示 {{rows.shown}} 条记录  ",
                "paragraphs": ["列   平均值为 {{c02.mean}}，\n中位数为 {{c02.median}}。"],
                "caveats": [],
            },
            ensure_ascii=False,
        ),
        allowed_labels=make_snapshot().labels,
        settings=Settings(language="简体中文"),
    )
    assert draft.headline == "本页展示 {{rows.shown}} 条记录"
    assert draft.paragraphs == ("列 平均值为 {{c02.mean}}， 中位数为 {{c02.median}}。",)
    assert draft.caveats == ()


def test_baseline_templates_use_only_computed_placeholders_and_pass_validation_for_small_table():
    snapshot = make_snapshot()
    baseline = baseline_draft(snapshot)
    labels = set(cited_labels(baseline))
    assert labels.issubset(snapshot.labels)
    assert all("{{" in field for field in (baseline.headline, *baseline.paragraphs))
    # The deterministic baseline does not claim to be a model draft, but its
    # templates still satisfy exactly the same placeholder and numeral checks.
    draft = validate_draft(
        json.dumps(baseline.as_dict()),
        allowed_labels=snapshot.labels,
        settings=Settings(max_paragraphs=6),
    )
    assert draft == baseline
    empty = make_snapshot(rows=[], total=0)
    empty_baseline = baseline_draft(empty)
    assert "{{rows.shown}}" in empty_baseline.headline
    assert any("empty" in paragraph for paragraph in empty_baseline.paragraphs)


def test_baseline_reports_truncation_without_any_model():
    snapshot = make_snapshot(total=9, limit=3)
    draft = baseline_draft(snapshot)
    text = " ".join((draft.headline, *draft.paragraphs, *draft.caveats))
    assert "{{rows.omitted}}" in text
    assert "only the displayed rows" in text
    assert cited_labels(draft)
    assert len(draft.paragraphs) == 4  # intro plus one per column


def test_strict_json_loads_rejects_duplicate_keys_and_nonfinite_constants():
    assert strict_json_loads('{"a": 1}') == {"a": 1}
    with pytest.raises(ValueError):
        strict_json_loads('{"a": 1, "a": 2}')
    for bad in ('{"a": NaN}', '{"a": Infinity}', '{"a": -Infinity}'):
        with pytest.raises(ValueError):
            strict_json_loads(bad)


def test_ollama_envelope_validation():
    assert extract_ollama_content(b'{"done":true,"message":{"content":"hi"}}') == "hi"
    for body in (
        b"not json",
        b"[]",
        b'{"done":false,"message":{"content":"hi"}}',
        b'{"done":true,"message":{"content":7}}',
        b'{"done":true,"message":null}',
        b'{"error":"model missing"}',
        b'{"done":true,"done":true,"message":{"content":"hi"}}',
    ):
        with pytest.raises(ModelUnavailable):
            extract_ollama_content(body)


def test_client_sends_bounded_ollama_json_and_returns_content():
    settings = Settings(model_name="test-model", num_predict=123, timeout_seconds=5.0)
    seen: dict = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["request"] = request
        payload = json.loads(request.content)
        assert payload["model"] == "test-model"
        assert payload["stream"] is False
        assert payload["format"] == _response_schema()
        assert payload["format"]["required"] == ["headline", "paragraphs", "caveats"]
        assert payload["format"]["additionalProperties"] is False
        assert payload["options"] == {"temperature": 0, "num_predict": 123}
        assert payload["messages"][0]["role"] == "system"
        return httpx.Response(
            200,
            json={"done": True, "message": {"role": "assistant", "content": valid_draft_json()}},
        )

    transport = httpx.MockTransport(handler)
    client = OllamaClient.from_settings(settings, transport=transport)
    result = asyncio.run(
        client.generate(
            [
                {"role": "system", "content": "bounded instructions"},
                {"role": "user", "content": "statistics only"},
            ]
        )
    )
    assert result == valid_draft_json()
    assert seen["request"].method == "POST"
    assert str(seen["request"].url) == "http://127.0.0.1:11434/api/chat"
    assert len(seen["request"].content) <= settings.max_request_bytes
    draft = validate_draft(result, allowed_labels=make_snapshot().labels, settings=settings)
    assert draft.headline.startswith("A compact look")


def test_think_control_is_only_sent_when_explicitly_configured():
    messages = [{"role": "user", "content": "hello"}]
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        return httpx.Response(
            200,
            json={"done": True, "message": {"role": "assistant", "content": valid_draft_json()}},
        )

    transport = httpx.MockTransport(handler)
    asyncio.run(OllamaClient.from_settings(Settings(), transport=transport).generate(messages))
    assert "think" not in seen[0]
    asyncio.run(
        OllamaClient.from_settings(Settings(think=False), transport=transport).generate(messages)
    )
    assert seen[1]["think"] is False
    assert Settings.from_mapping({"think": False}).think is False
    assert Settings.from_mapping({"think": None}).think is None
    with pytest.raises(ConfigurationError):
        Settings.from_mapping({"think": "false"})
    # The serialized prompt/schema length accounts for the extra field.
    package = prepare_model_request(make_snapshot(), Settings(think=False))
    user = package.messages[-1]["content"]
    assert "DATA_BEGIN" in user and len(user) > 100


def test_client_rejects_non_200_timeout_and_oversized_streaming_response():
    settings = Settings()
    messages = [{"role": "user", "content": "hello"}]

    def unavailable(request):
        return httpx.Response(503, content=b"busy")

    with pytest.raises(ModelUnavailable, match="HTTP 503"):
        asyncio.run(
            OllamaClient.from_settings(settings, transport=httpx.MockTransport(unavailable)).generate(messages)
        )

    def timeout(request):
        raise httpx.ReadTimeout("simulated timeout", request=request)

    with pytest.raises(ModelTimeout):
        asyncio.run(
            OllamaClient.from_settings(settings, transport=httpx.MockTransport(timeout)).generate(messages)
        )

    def too_large(request):
        return httpx.Response(
            200,
            content=b'{"done":true,"message":{"content":"' + b"x" * 40000 + b'"}}',
        )

    with pytest.raises(ModelResponseTooLarge):
        asyncio.run(
            OllamaClient.from_settings(settings, transport=httpx.MockTransport(too_large)).generate(messages)
        )

    client = OllamaClient.from_settings(settings)
    with pytest.raises(ModelConfigurationError):
        asyncio.run(client.generate([{"role": "user", "content": "x" * 70000}]))


def test_endpoint_allow_list_rejects_remote_plain_http_unapproved_and_credentials():
    with pytest.raises(ConfigurationError):
        validate_endpoint("http://example.com/api/chat", ("example.com",))
    with pytest.raises(ConfigurationError):
        validate_endpoint("https://example.com/api/chat", ("localhost", "127.0.0.1"))
    with pytest.raises(ConfigurationError):
        validate_endpoint("https://user:pass@example.com/api/chat", ("example.com",))
    with pytest.raises(ConfigurationError):
        validate_endpoint("https://example.com/other", ("example.com",))
    validate_endpoint("https://models.example.edu/api/chat", ("models.example.edu",))
    validate_endpoint("http://localhost:11434/api/chat", ("localhost",))


def test_settings_validate_ranges_types_and_unknown_keys():
    settings = Settings.from_mapping(
        {
            "model_name": "qwen2.5:7b",
            "default_limit": "7",
            "max_limit": 12,
            "timeout_seconds": "3.5",
            "allowed_model_hosts": "localhost, 127.0.0.1",
        }
    )
    assert settings.default_limit == 7 and settings.max_limit == 12
    assert settings.timeout_seconds == 3.5
    assert Settings.from_mapping({"max_paragraphs": 16}).max_paragraphs == 16
    for mapping in (
        {"unknown_key": 1},
        {"default_limit": 50, "max_limit": 10},
        {"max_limit": True},
        {"timeout_seconds": "fast"},
        {"allowed_model_hosts": ""},
        {"max_prompt_chars": 999999},
        {"model_endpoint": "https://not-approved.example/api/chat"},
    ):
        with pytest.raises(ConfigurationError):
            Settings.from_mapping(mapping)
