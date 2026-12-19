"""Datasette hooks for evidence-linked, human-approved result commentary."""

from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urlsplit

from datasette import Response, hookimpl

from .baseline import baseline_draft
from .config import ConfigurationError, PLUGIN_NAME, Settings
from .evidence import (
    EvidenceError,
    EvidenceReadError,
    EvidenceTimeout,
    InvalidLimit,
    InvalidMode,
    UnknownDatabase,
    UnknownTable,
    UnsupportedDatabase,
    completeness_notice,
    list_visible_sources,
    load_snapshot,
    parse_limit,
)
from .model import (
    ModelError,
    OllamaClient,
    cited_labels,
    prepare_model_request,
    validate_draft,
)
from .render import (
    evidence_url,
    render_commentary_page,
    render_error_page,
    render_evidence_page,
    render_landing_page,
)

__version__ = "0.1.0"


_SECURITY_HEADERS = {
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "default-src 'self' data: blob:; style-src 'unsafe-inline'; "
        "script-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; "
        "frame-ancestors 'self'"
    ),
}


def _html(body: str, status: int = 200) -> Response:
    return Response.html(body, status=status, headers=dict(_SECURITY_HEADERS))


def _json(payload: Any, status: int = 200, headers: dict[str, str] | None = None) -> Response:
    combined = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}
    if headers:
        combined.update(headers)
    return Response(
        json.dumps(payload, ensure_ascii=False, allow_nan=False),
        status=status,
        headers=combined,
        content_type="application/json; charset=utf-8",
    )


def _safe_filename(value: str, fallback: str = "evidence") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-._")
    return cleaned[:80] or fallback


def _wants_json(request: Any) -> bool:
    accept = request.headers.get("accept", "")
    return (
        "application/json" in accept
        and "text/html" not in accept
    ) or request.args.get("format") == "json"


@hookimpl
def table_actions(datasette, actor, database, table, request):
    return [
        {
            "href": evidence_url(datasette, database, table),
            "label": "Evidence-linked commentary…",
        }
    ]


@hookimpl
def menu_links(datasette, actor, request):
    return [
        {
            "href": datasette.urls.path("/-/evidence-commentary"),
            "label": "Evidence commentary",
        }
    ]


@hookimpl
def register_output_renderer(datasette):
    return {
        "extension": "evidence",
        "render": _render_evidence,
        "can_render": _can_render_evidence,
    }


def _can_render_evidence(table, view_name):
    """Offer the machine-readable snapshot on table and view results only."""

    return view_name == "table" and bool(table)


async def _render_evidence(datasette, database, table, request, view_name=None):
    if request.method != "GET":
        return _json(
            {"ok": False, "error": {"code": "method_not_allowed", "message": "Use GET."}},
            status=405,
        )
    if view_name != "table" or not isinstance(table, str) or not table:
        return _json(
            {
                "ok": False,
                "error": {
                    "code": "not_a_table",
                    "message": "The evidence renderer is available on table and view pages only.",
                },
            },
            status=404,
        )
    if not await _allowed(datasette, request, database, table):
        return _json(
            {"ok": False, "error": {"code": "forbidden", "message": "Not allowed."}},
            status=403,
        )
    try:
        settings = Settings.from_datasette(datasette)
        # ``limit`` is treated by Datasette's table view as a column filter.
        # ``_size`` is the reserved pagination parameter and is ignored by the
        # filter builder, so the renderer reads that instead.
        limit = parse_limit(
            request.args.get("_size"),
            settings.default_limit,
            settings.max_limit,
        )
        snapshot = load_snapshot(
            datasette,
            database,
            table,
            limit=limit,
            max_limit=settings.max_limit,
            max_cell_chars=settings.max_cell_chars,
            read_timeout_seconds=settings.max_read_seconds,
        )
    except ConfigurationError as ex:
        return _json(
            {"ok": False, "error": {"code": ex.code, "message": ex.public_message}},
            status=500,
        )
    except EvidenceError as ex:
        return _json(
            {"ok": False, "error": {"code": ex.code, "message": _evidence_message(ex)}},
            status=_evidence_status(ex),
        )
    filename = _safe_filename(f"{snapshot.database}-{snapshot.table}-evidence") + ".json"
    return _json(
        snapshot.as_dict(include_preview=True),
        headers={"Content-Disposition": f'inline; filename="{filename}"'},
    )


def _evidence_status(ex: EvidenceError) -> int:
    if isinstance(ex, (UnknownDatabase, UnknownTable)):
        return 404
    if isinstance(ex, (InvalidLimit, InvalidMode)):
        return 400
    if isinstance(ex, EvidenceTimeout):
        return 504
    if isinstance(ex, UnsupportedDatabase):
        return 400
    if isinstance(ex, EvidenceReadError):
        return 500
    return 500


def _evidence_message(ex: EvidenceError) -> str:
    if isinstance(ex, UnknownDatabase):
        return "That database is not loaded in this Datasette instance."
    if isinstance(ex, UnknownTable):
        return "That table or view was not found in this database."
    if isinstance(ex, InvalidLimit):
        return "The preview limit must be a positive whole number."
    if isinstance(ex, InvalidMode):
        return "Choose the model action or the statistics-only action."
    if isinstance(ex, EvidenceTimeout):
        return "The database took too long to read. No partial evidence was returned."
    if isinstance(ex, UnsupportedDatabase):
        return "Evidence previews require a file-backed SQLite database."
    return "The database could not be read safely. No evidence was returned."


async def _allowed(
    datasette: Any, request: Any, database: str | None = None, table: str | None = None
) -> bool:
    if not await datasette.permission_allowed(
        request.actor, "view-instance", None, default=True
    ):
        return False
    if table is not None and not await datasette.permission_allowed(
        request.actor, "view-table", (database, table), default=True
    ):
        return False
    return True


@hookimpl
def register_routes(datasette):
    return [
        (r"^/-/evidence-commentary/?$", _landing_view),
        (
            r"^/-/evidence-commentary/(?P<database>[^/]+)/(?P<table>[^/]+)/generate$",
            _generate_view,
        ),
        (
            r"^/-/evidence-commentary/(?P<database>[^/]+)/(?P<table>[^/]+)$",
            _evidence_view,
        ),
    ]


async def _landing_view(request, datasette):
    if request.method != "GET":
        return _html(render_error_page(datasette, "Method not allowed", "Use GET for this page."), 405)
    if not await _allowed(datasette, request):
        return _html(
            render_error_page(datasette, "Not allowed", "You do not have access to this instance."),
            403,
        )
    sources: list[tuple[str, list[str]]] = []
    for database, tables in list_visible_sources(datasette):
        permitted = []
        for table in tables:
            if await datasette.permission_allowed(
                request.actor, "view-table", (database, table), default=True
            ):
                permitted.append(table)
        if permitted:
            sources.append((database, permitted))
    return _html(render_landing_page(datasette, sources))


async def _evidence_view(request, datasette):
    if request.method != "GET":
        return _html(render_error_page(datasette, "Method not allowed", "Use GET for this page."), 405)
    database = request.url_vars["database"]
    table = request.url_vars["table"]
    if not await _allowed(datasette, request, database, table):
        return _html(
            render_error_page(datasette, "Not allowed", "You do not have access to this table."),
            403,
        )
    try:
        settings = Settings.from_datasette(datasette)
        limit = parse_limit(
            request.args.get("limit"), settings.default_limit, settings.max_limit
        )
        snapshot = load_snapshot(
            datasette,
            database,
            table,
            limit=limit,
            max_limit=settings.max_limit,
            max_cell_chars=settings.max_cell_chars,
            read_timeout_seconds=settings.max_read_seconds,
        )
    except ConfigurationError as ex:
        return _html(
            render_error_page(datasette, "Configuration needs attention", ex.public_message),
            500,
        )
    except EvidenceError as ex:
        return _html(
            render_error_page(datasette, "Evidence unavailable", _evidence_message(ex)),
            _evidence_status(ex),
        )
    if request.args.get("format") == "json":
        filename = _safe_filename(f"{snapshot.database}-{snapshot.table}-evidence") + ".json"
        return _json(
            snapshot.as_dict(include_preview=True),
            headers={"Content-Disposition": f'inline; filename="{filename}"'},
        )
    return _html(render_evidence_page(datasette, snapshot, request, settings))


def _draft_response(
    snapshot: Any,
    draft: Any,
    *,
    draft_source: str,
    draft_source_detail: str,
    prompt_labels: tuple[str, ...] | None = None,
) -> dict[str, Any]:
    return {
        "ok": True,
        "draft_source": draft_source,
        "draft_source_detail": draft_source_detail,
        "draft": draft.as_dict(),
        "cited_labels": list(cited_labels(draft)),
        "all_labels": sorted(snapshot.labels),
        "prompt_labels": list(prompt_labels) if prompt_labels is not None else [],
        "evidence": snapshot.as_dict(include_preview=True),
        "completeness_notice": completeness_notice(snapshot),
    }


async def _generate_view(request, datasette):
    if request.method != "POST":
        return _html(
            render_error_page(datasette, "Method not allowed", "Generating a draft requires the explicit POST action."),
            405,
        )
    database = request.url_vars["database"]
    table = request.url_vars["table"]
    if not await _allowed(datasette, request, database, table):
        return _html(
            render_error_page(datasette, "Not allowed", "You do not have access to this table."),
            403,
        )
    wants_json = _wants_json(request)
    try:
        settings = Settings.from_datasette(datasette)
        post = await request.post_vars()
        mode = str(post.get("mode") or "model")
        if mode not in {"model", "baseline"}:
            raise InvalidMode("mode must be model or baseline")
        limit = parse_limit(
            post.get("limit", request.args.get("limit")),
            settings.default_limit,
            settings.max_limit,
        )
        snapshot = load_snapshot(
            datasette,
            database,
            table,
            limit=limit,
            max_limit=settings.max_limit,
            max_cell_chars=settings.max_cell_chars,
            read_timeout_seconds=settings.max_read_seconds,
        )
    except ConfigurationError as ex:
        if wants_json:
            return _json(
                {"ok": False, "error": {"code": ex.code, "message": ex.public_message}},
                status=500,
            )
        return _html(
            render_error_page(datasette, "Configuration needs attention", ex.public_message),
            500,
        )
    except EvidenceError as ex:
        if wants_json:
            return _json(
                {"ok": False, "error": {"code": ex.code, "message": _evidence_message(ex)}},
                status=_evidence_status(ex),
            )
        return _html(
            render_error_page(datasette, "Evidence unavailable", _evidence_message(ex)),
            _evidence_status(ex),
        )

    if mode == "baseline":
        draft = baseline_draft(snapshot)
        response = _draft_response(
            snapshot,
            draft,
            draft_source="Statistics-only wording · no model used",
            draft_source_detail="Deterministic sentences assembled by the plugin from this snapshot.",
        )
        if wants_json:
            return _json(response)
        return _html(
            render_commentary_page(
                datasette,
                snapshot,
                draft,
                settings,
                request,
                draft_source=response["draft_source"],
                draft_source_detail=response["draft_source_detail"],
            )
        )

    if snapshot.truncation.rows_shown == 0:
        draft = baseline_draft(snapshot)
        response = _draft_response(
            snapshot,
            draft,
            draft_source="Statistics-only wording · model skipped for an empty result",
            draft_source_detail="There are no displayed rows for a model to interpret.",
        )
        if wants_json:
            return _json(response)
        return _html(
            render_commentary_page(
                datasette,
                snapshot,
                draft,
                settings,
                request,
                draft_source=response["draft_source"],
                draft_source_detail=response["draft_source_detail"],
            )
        )

    try:
        package = prepare_model_request(snapshot, settings)
        endpoint_host = urlsplit(settings.model_endpoint).hostname or ""
        client = OllamaClient.from_settings(settings)
        raw_content = await client.generate(package.messages)
        draft = validate_draft(
            raw_content,
            allowed_labels=package.allowed_labels,
            settings=settings,
        )
    except ModelError as ex:
        if wants_json:
            return _json(
                {"ok": False, "error": {"code": ex.code, "message": ex.public_message}},
                status=ex.status,
            )
        return _html(
            render_evidence_page(
                datasette,
                snapshot,
                request,
                settings,
                error_message=ex.public_message,
            ),
            ex.status,
        )
    except Exception:
        # Defensive boundary: never show partially generated wording.  Do not
        # reflect exception text because it may include model or database data.
        if wants_json:
            return _json(
                {"ok": False, "error": {"code": "unexpected_error", "message": "The draft could not be produced safely."}},
                status=500,
            )
        return _html(
            render_evidence_page(
                datasette,
                snapshot,
                request,
                settings,
                error_message="The draft could not be produced safely. No model wording was shown.",
            ),
            500,
        )

    source = "Ollama draft · not yet approved"
    detail = f"Model {settings.model_name} at {endpoint_host}. No wording is used until you approve it."
    response = _draft_response(
        snapshot,
        draft,
        draft_source=source,
        draft_source_detail=detail,
        prompt_labels=package.statistics_sent,
    )
    if wants_json:
        return _json(response)
    return _html(
        render_commentary_page(
            datasette,
            snapshot,
            draft,
            settings,
            request,
            draft_source=source,
            draft_source_detail=detail,
        )
    )


__all__ = [
    "__version__",
    "PLUGIN_NAME",
    "table_actions",
    "menu_links",
    "register_output_renderer",
    "register_routes",
]
