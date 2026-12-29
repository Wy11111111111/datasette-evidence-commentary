"""Server-side HTML for the evidence, editor, and landing pages.

All dynamic text is escaped.  Raw preview cells are never interpolated as HTML
and are never sent to the model.  The browser receives the evidence snapshot as
escaped JSON and only ever resolves approved statistic placeholders through
``textContent``/DOM nodes.
"""

from __future__ import annotations

import html
import json
from importlib import resources
from typing import Any, Iterable, Mapping
from urllib.parse import quote, urlencode

from .config import Settings
from .evidence import EvidenceSnapshot, Statistic, completeness_notice
from .model import Draft, TOKEN_RE


def esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def static_text(name: str) -> str:
    return resources.files("datasette_evidence_commentary").joinpath("static", name).read_text(
        encoding="utf-8"
    )


def embed_json(value: Any) -> str:
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return (
        text.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _url_path(datasette: Any, path: str) -> str:
    return datasette.urls.path(path)


def evidence_url(datasette: Any, database: str, table: str, limit: int | None = None) -> str:
    path = f"/-/evidence-commentary/{quote(database, safe='')}/{quote(table, safe='')}"
    url = _url_path(datasette, path)
    return url + ("?" + urlencode({"limit": limit}) if limit is not None else "")


def generate_url(datasette: Any, database: str, table: str) -> str:
    return _url_path(
        datasette,
        f"/-/evidence-commentary/{quote(database, safe='')}/{quote(table, safe='')}/generate",
    )


def imported_evidence_url(datasette: Any, import_id: str, limit: int | None = None) -> str:
    url = _url_path(
        datasette,
        f"/-/evidence-commentary/imports/{quote(import_id, safe='')}",
    )
    return url + ("?" + urlencode({"limit": limit}) if limit is not None else "")


def imported_generate_url(datasette: Any, import_id: str) -> str:
    return _url_path(
        datasette,
        f"/-/evidence-commentary/imports/{quote(import_id, safe='')}/generate",
    )


def table_url(datasette: Any, database: str, table: str) -> str:
    return _url_path(
        datasette,
        f"/{quote(database, safe='')}/{quote(table, safe='')}",
    )


def render_resolved_html(text: str, facts: Mapping[str, Statistic]) -> str:
    """Escape a validated template, wrapping computed values in a span."""

    pieces: list[str] = []
    last = 0
    for match in TOKEN_RE.finditer(text):
        pieces.append(esc(text[last : match.start()]))
        label = match.group(1)
        fact = facts.get(label)
        if fact is None:
            pieces.append(esc(match.group(0)))
        else:
            pieces.append(
                '<span class="computed-value" data-label="'
                + esc(label)
                + '" title="'
                + esc(fact.definition)
                + '">'
                + esc(fact.display)
                + "</span>"
            )
        last = match.end()
    pieces.append(esc(text[last:]))
    return "".join(pieces)


def _reader_preview(draft: Draft, snapshot: EvidenceSnapshot) -> dict[str, str]:
    facts = snapshot.facts
    return {
        "headline": render_resolved_html(draft.headline, facts),
        "paragraphs": "".join(
            f"<p>{render_resolved_html(paragraph, facts)}</p>"
            for paragraph in draft.paragraphs
        ),
        "caveats": "".join(
            f"<li>{render_resolved_html(caveat, facts)}</li>"
            for caveat in draft.caveats
        ),
    }


def _page(
    *,
    title: str,
    body: str,
    datasette: Any,
    body_class: str = "",
    extra_scripts: str = "",
) -> str:
    css = static_text("commentary.css")
    home = esc(_url_path(datasette, "/"))
    landing = esc(_url_path(datasette, "/-/evidence-commentary"))
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{esc(title)}</title>\n"
        f"<style>{css}</style>\n"
        "</head>\n"
        f'<body class="{esc(body_class)}">\n'
        '<a class="skip-link" href="#main">Skip to content</a>\n'
        '<header class="site-header"><div class="wrap header-inner">\n'
        f'<a class="brand" href="{landing}"><span class="brand-mark" aria-hidden="true">E</span>'
        '<span class="brand-text">Evidence commentary <small>for Datasette</small></span></a>\n'
        '<nav aria-label="Primary">'
        f'<a href="{home}">Datasette</a>'
        f'<a href="{landing}">Tables</a>'
        "</nav>\n</div></header>\n"
        f'<main id="main" class="wrap page">{body}</main>\n'
        '<footer class="site-footer"><div class="wrap footer-inner">'
        "<span>Computed here. Edited by a person. Read-only by design.</span>"
        "<span>Evidence-linked result commentary</span>"
        "</div></footer>\n"
        f"{extra_scripts}\n"
        "</body>\n</html>\n"
    )


def _facts_ribbon(snapshot: EvidenceSnapshot) -> str:
    labels = ("rows.shown", "rows.total", "columns.count", "columns.numeric")
    cards: list[str] = []
    for label in labels:
        fact = snapshot.facts[label]
        cards.append(
            '<div class="fact-card">'
            f'<div class="fact-label">{esc(label)}</div>'
            f'<div class="fact-value">{esc(fact.display)}</div>'
            f'<div class="fact-definition">{esc(fact.definition)}</div>'
            "</div>"
        )
    return '<div class="fact-ribbon">' + "".join(cards) + "</div>"


def _notice(snapshot: EvidenceSnapshot) -> str:
    notice = completeness_notice(snapshot)
    if snapshot.truncation.is_truncated:
        cls = "notice notice-warning"
        kicker = "Incomplete result"
    elif snapshot.truncation.rows_shown == 0:
        cls = "notice notice-neutral"
        kicker = "Empty result"
    else:
        cls = "notice notice-ok"
        kicker = "Complete preview"
    return (
        f'<aside class="{cls}" role="status">'
        f'<div class="notice-kicker">{esc(kicker)}</div>'
        f"<p>{esc(notice)}</p>"
        "</aside>"
    )


def _preview_table(snapshot: EvidenceSnapshot) -> str:
    if not snapshot.columns:
        return '<div class="empty-box">This result has no columns to preview.</div>'
    head = "".join(f"<th scope=\"col\">{esc(column)}</th>" for column in snapshot.columns)
    rows_html: list[str] = []
    for row in snapshot.preview_rows:
        cells: list[str] = []
        for text, is_null in zip(row.cells, row.nulls):
            cls = ' class="null-cell"' if is_null else ""
            cells.append(f"<td{cls}>{esc(text)}</td>")
        rows_html.append("<tr>" + "".join(cells) + "</tr>")
    if not rows_html:
        body = (
            f'<tr><td class="empty-cell" colspan="{len(snapshot.columns)}">'
            "No rows were returned by this result.</td></tr>"
        )
    else:
        body = "".join(rows_html)
    return (
        '<div class="table-scroll" tabindex="0" role="region" aria-label="Bounded result preview">'
        '<table class="preview-table"><thead><tr>'
        + head
        + "</tr></thead><tbody>"
        + body
        + "</tbody></table></div>"
    )


def _stat_cards(snapshot: EvidenceSnapshot) -> str:
    grouped: dict[int, list[Statistic]] = {}
    for stat in snapshot.statistics:
        if stat.column_index is not None:
            grouped.setdefault(stat.column_index, []).append(stat)
    cards: list[str] = []
    for index, column_name in enumerate(snapshot.columns):
        stats = grouped.get(index, [])
        numeric = any(item.stat == "min" for item in stats)
        kind = "numeric" if numeric else "non-numeric or all NULL"
        slug = f"c{index + 1:02d}"
        rows: list[str] = []
        for stat in stats:
            rows.append(
                '<div class="stat-row">'
                f'<div class="stat-key"><code>{esc(stat.label)}</code>'
                f'<span class="stat-name">{esc(stat.stat.replace("_", " "))}</span></div>'
                f'<div class="stat-reading"><strong>{esc(stat.display)}</strong>'
                f'<p>{esc(stat.definition)}</p><span class="raw-value">raw value: {esc(stat.value)}</span></div>'
                "</div>"
            )
        cards.append(
            '<article class="column-card">'
            '<header class="column-head">'
            f'<div><span class="column-slug">{esc(slug)}</span><h3>{esc(column_name)}</h3></div>'
            f'<span class="kind-badge">{esc(kind)}</span>'
            "</header>"
            '<div class="stat-list">'
            + "".join(rows)
            + "</div></article>"
        )
    if not cards:
        return '<p class="muted">No column statistics are available.</p>'
    return '<div class="column-grid">' + "".join(cards) + "</div>"


def _csrf_hidden(request: Any) -> str:
    token = ""
    generator = (request.scope or {}).get("csrftoken")
    if callable(generator):
        token = generator() or ""
    if not token:
        token = request.cookies.get("ds_csrftoken", "")
    return f'<input type="hidden" name="csrftoken" value="{esc(token)}">'


def render_landing_page(
    datasette: Any,
    sources: Iterable[tuple[str, list[str]]],
    request: Any,
    settings: Settings,
    imports: Iterable[Any] = (),
) -> str:
    import_action = _url_path(datasette, "/-/evidence-commentary/import")
    cards: list[str] = []
    for database, tables in sources:
        for table in tables:
            href = evidence_url(datasette, database, table)
            cards.append(
                '<a class="source-card" href="' + esc(href) + '">'
                f'<span class="source-db">{esc(database)}</span>'
                f'<strong>{esc(table)}</strong>'
                '<span class="source-arrow" aria-hidden="true">→</span>'
                "</a>"
            )
    if cards:
        table_section = (
            '<section class="section">'
            '<div class="section-heading"><div><span class="eyebrow">Choose a loaded source</span>'
            "<h2>Tables and views available for commentary</h2></div></div>"
            '<div class="source-grid">' + "".join(cards) + "</div></section>"
        )
    else:
        table_section = (
            '<section class="section"><div class="empty-box">'
            "No file-backed tables or views are loaded. Start Datasette with a SQLite "
            "database to create an evidence snapshot."
            "</div></section>"
        )

    import_cards: list[str] = []
    for item in imports:
        href = imported_evidence_url(datasette, item.import_id)
        created = str(item.created_at)[:10]
        import_cards.append(
            '<a class="source-card import-card" href="' + esc(href) + '">'
            '<span class="source-db">Your CSV import</span>'
            f"<strong>{esc(item.label)}</strong>"
            f'<span class="source-meta">{item.rows:,} rows · {len(item.columns)} columns · '
            f"imported {esc(created)}</span>"
            '<span class="source-arrow" aria-hidden="true">→</span>'
            "</a>"
        )
    if import_cards:
        imports_html = '<div class="source-grid">' + "".join(import_cards) + "</div>"
    else:
        imports_html = (
            '<div class="empty-box">No CSV files have been imported yet. '
            "Your imports will appear here for later analysis.</div>"
        )

    steps = (
        "Choose or import data", "Confirm analysis range", "Review statistics",
        "Generate report", "Edit and approve", "Export",
    )
    step_html = "".join(
        f'<li><span>{index}</span>{esc(label)}</li>'
        for index, label in enumerate(steps, start=1)
    )
    body = (
        '<section class="hero hero-home">'
        '<div class="eyebrow">Read-only evidence · editable wording</div>'
        "<h1>Make a table add up—<br><em>without letting a model invent the numbers.</em></h1>"
        '<p class="lede">Pick a loaded table or import your own CSV. Confirm how many rows '
        "to analyse, review the computed statistics, then generate a report. You can edit "
        "and must approve the wording before exporting it with its evidence sheet.</p>"
        '<div class="trust-row">'
        '<div class="trust-card"><span class="trust-icon">∑</span><h3>Figures come from code</h3>'
        "<p>Readers see computed values. Model text may only name approved placeholders; "
        "literal digits are rejected.</p></div>"
        '<div class="trust-card"><span class="trust-icon">✎</span><h3>People approve the prose</h3>'
        "<p>Every draft is editable. Export stays locked until a reader validates and "
        "approves it in the browser.</p></div>"
        '<div class="trust-card"><span class="trust-icon">◒</span><h3>The database stays untouched</h3>'
        "<p>Evidence reads use a separate read-only SQLite connection with query-only "
        "mode enforced.</p></div>"
        "</div></section>" + table_section
        + '<section class="section import-section" id="import">'
        '<div class="section-heading"><div><span class="eyebrow">Use your own data</span>'
        "<h2>Import a CSV file</h2></div></div>"
        '<div class="import-grid">'
        f'<form method="post" action="{esc(import_action)}" enctype="multipart/form-data" '
        'class="import-form">'
        + _csrf_hidden(request)
        + '<label class="file-label" for="csv-file">Choose a UTF-8 CSV file</label>'
        '<input id="csv-file" name="file" type="file" accept=".csv,text/csv" required>'
        '<button class="btn btn-primary" type="submit">Import CSV &amp; preview</button>'
        "</form>"
        '<div class="import-help">'
        "<p>Your upload is copied into a separate, plugin-owned local analysis store. "
        "It is never added to the databases Datasette serves, and its preview rows are "
        "never sent to the model. Only the computed statistics and their labels are "
        "used for a generated report.</p>"
        "<ul>"
        f"<li>Maximum <strong>{settings.max_import_bytes:,} bytes</strong>, "
        f"<strong>{settings.max_import_rows:,} data rows</strong> and "
        f"<strong>{settings.max_import_columns:,} columns</strong>.</li>"
        "<li>The first non-blank row supplies column names; blank cells become NULL.</li>"
        "<li>Imports are stored unencrypted on this server. Anyone who can open this "
        "page can see the list, so use non-sensitive data and apply Datasette "
        "permissions accordingly.</li>"
        "</ul></div></div>"
        '<div class="import-list-heading"><h3>Your imported datasets</h3>'
        '<span class="small-note">Kept locally in the plugin import directory.</span></div>'
        + imports_html
        + "</section>"
        '<section class="section workflow-section">'
        '<div class="section-heading"><div><span class="eyebrow">How it works</span>'
        "<h2>A six-step, human-reviewed flow</h2></div></div>"
        '<ol class="workflow-steps">' + step_html + "</ol></section>"
    )
    return _page(title="Evidence commentary for Datasette", body=body, datasette=datasette)


def _range_panel(snapshot: EvidenceSnapshot, settings: Settings, base_href: str) -> str:
    truncation = snapshot.truncation
    total = truncation.rows_total
    shown = truncation.rows_shown
    max_limit = settings.max_limit
    if total == 0:
        summary = "This source has no rows to analyse."
        quick = ""
    elif shown == total:
        summary = (
            f'All <strong>{total:,}</strong> source rows are included in this analysis. '
            "Column statistics cover every row."
        )
        quick = '<span class="range-complete">All rows included</span>'
    elif total <= max_limit:
        summary = (
            f'<strong>{shown:,}</strong> of <strong>{total:,}</strong> source rows are '
            "currently included. The remaining rows are excluded from every column statistic."
        )
        all_href = base_href + "?" + urlencode({"limit": total})
        quick = (
            f'<a class="btn btn-quiet btn-small" href="{esc(all_href)}">'
            f"Analyse all {total:,} rows</a>"
        )
    else:
        summary = (
            f'<strong>{shown:,}</strong> of <strong>{total:,}</strong> source rows are '
            "currently included. This instance allows at most "
            f"<strong>{max_limit:,}</strong> rows in one analysis, so not all source "
            "rows can be included together."
        )
        quick = (
            '<span class="range-complete range-capped">'
            f"Range capped at {max_limit:,} rows</span>"
        )
    return (
        '<section class="section range-panel" id="range">'
        '<div class="section-heading"><div><span class="eyebrow">Step 2 · confirm analysis range</span>'
        "<h2>Choose how many rows to analyse</h2></div>"
        f'<div class="section-meta">{shown:,} of {total:,} rows included</div></div>'
        '<p class="section-note">Statistics and the generated report describe only the '
        "included rows. Choose a smaller range for a quicker preview, or include all "
        "rows when the source fits this instance's limit.</p>"
        '<div class="range-controls">'
        f'<form method="get" action="{esc(base_href)}" class="range-form">'
        '<label for="analysis-limit">Rows to analyse</label>'
        f'<input id="analysis-limit" name="limit" type="number" min="1" '
        f'max="{max_limit}" step="1" value="{snapshot.limit}" inputmode="numeric" required>'
        f'<span class="range-of">of {total:,} source rows (maximum {max_limit:,})</span>'
        '<button class="btn btn-primary" type="submit">Update analysis range</button>'
        "</form>"
        + quick
        + "</div>"
        f'<p class="range-summary">{summary}</p>'
        "</section>"
    )


def _generation_progress() -> str:
    return (
        '<div class="generation-overlay" id="generation-progress" hidden>'
        '<div class="generation-card" role="status" aria-live="polite">'
        '<span class="spinner" aria-hidden="true"></span>'
        '<div><div class="generation-kicker" id="generation-kicker">Working locally</div>'
        '<h2 id="generation-title">Waiting for Ollama…</h2>'
        '<p id="generation-message">Local generation can take several minutes. '
        "Keep this tab open; the page will update when the draft is ready.</p>"
        '<p class="generation-timer">Elapsed time '
        '<strong id="generation-elapsed">0:00</strong></p>'
        "</div></div></div>"
    )


def render_evidence_page(
    datasette: Any,
    snapshot: EvidenceSnapshot,
    request: Any,
    settings: Settings,
    *,
    error_message: str | None = None,
    evidence_href: str | None = None,
    evidence_base_href: str | None = None,
    generate_href: str | None = None,
) -> str:
    evidence_link = evidence_href or evidence_url(
        datasette, snapshot.database, snapshot.table, snapshot.limit
    )
    evidence_base = evidence_base_href or _url_path(
        datasette,
        "/-/evidence-commentary/"
        + quote(snapshot.database, safe="")
        + "/"
        + quote(snapshot.table, safe=""),
    )
    generate = generate_href or generate_url(
        datasette, snapshot.database, snapshot.table
    )
    json_url = evidence_link + ("&" if "?" in evidence_link else "?") + "format=json"
    truncated = snapshot.truncation.is_truncated
    error_html = ""
    if error_message:
        error_html = (
            '<div class="alert alert-error" role="alert">'
            '<strong>No model draft was shown.</strong> '
            + esc(error_message)
            + " The evidence below is unchanged. You can retry, or use the "
            "statistics-only wording."
            "</div>"
        )
    model_disabled = " disabled" if snapshot.truncation.rows_shown == 0 else ""
    body = (
        '<section class="hero">'
        '<div class="eyebrow">Evidence snapshot · read-only</div>'
        f'<h1>{esc(snapshot.database)} <span class="slash">/</span> {esc(snapshot.table)}</h1>'
        '<p class="lede">Review the bounded rows and their computed statistics before '
        "asking a model for any wording. The preview, definitions, and original records "
        "stay in view while you decide.</p>"
        '<div class="hero-actions">'
        '<a class="btn btn-primary" href="#request">Request commentary</a>'
        '<a class="btn btn-quiet" href="#range">Choose analysis range</a>'
        f'<a class="btn btn-quiet" href="{esc(json_url)}">Download evidence JSON</a>'
        "</div>"
        "</section>"
        + _facts_ribbon(snapshot)
        + _range_panel(snapshot, settings, evidence_base)
        + error_html
        + _notice(snapshot)
        + '<section class="section" id="preview">'
        '<div class="section-heading"><div><span class="eyebrow">Displayed rows</span>'
        "<h2>Bounded preview</h2></div>"
        f'<div class="section-meta">Showing <strong>{snapshot.truncation.rows_shown:,}</strong> '
        f"of <strong>{snapshot.truncation.rows_total:,}</strong> source rows</div></div>"
        '<p class="section-note">Long cell text is shortened for display. Preview text '
        "is treated as untrusted and never included in a model request.</p>"
        + _preview_table(snapshot)
        + "</section>"
        + '<section class="section">'
        '<div class="section-heading"><div><span class="eyebrow">Computed evidence</span>'
        "<h2>Statistics and their definitions</h2></div>"
        f'<div class="section-meta">Snapshot <code>{esc(snapshot.snapshot_id[:19])}…</code></div></div>'
        '<p class="section-note">Labels are stable identifiers. Every reader-facing '
        "figure is substituted from this set after wording is approved.</p>"
        + _stat_cards(snapshot)
        + "</section>"
        + '<section class="request-panel" id="request">'
        '<div class="request-copy"><span class="eyebrow eyebrow-light">Step 4 · generate</span>'
        "<h2>Generate the report</h2>"
        "<p>Nothing is sent to the model until you choose the model action. It receives "
        "the computed statistics, their definitions, and schema names—not the preview "
        "rows. The returned wording opens as a full report you can read first, then "
        "edit if needed. It is never final copy until you approve it.</p>"
        '<ul class="check-list">'
        "<li>A bounded request and response, both capped in bytes.</li>"
        "<li>Strict JSON validation against the labels that were actually sent.</li>"
        "<li>An application-generated completeness notice that cannot be edited away.</li>"
        "</ul></div>"
        '<div class="request-box">'
        f'<form method="post" action="{esc(generate)}" class="request-form" data-generation-form>'
        + _csrf_hidden(request)
        + f'<input type="hidden" name="limit" value="{snapshot.limit}">'
        '<button class="btn btn-light btn-wide" type="submit" name="mode" value="model"'
        + model_disabled
        + ">Generate draft with Ollama</button>"
        '<button class="btn btn-outline-light btn-wide" type="submit" name="mode" value="baseline">'
        "Use statistics-only wording</button>"
        "</form>"
        f'<p class="model-note">Configured model: <code>{esc(settings.model_name)}</code></p>'
        '<p class="small-note">The model action contacts only the configured, allow-listed '
        "endpoint. The statistics-only action never leaves this application.</p>"
        "</div></section>"
        + _generation_progress()
    )
    extra = "<script>" + static_text("evidence-ui.js") + "</script>"
    return _page(
        title=f"Evidence: {snapshot.database} / {snapshot.table}",
        body=body,
        datasette=datasette,
        body_class="evidence-page",
        extra_scripts=extra,
    )


def _evidence_sheet_table(snapshot: EvidenceSnapshot) -> str:
    rows: list[str] = []
    for stat in snapshot.statistics:
        rows.append(
            "<tr>"
            f"<td><code>{esc(stat.label)}</code></td>"
            f"<td>{esc(stat.column_name) if stat.column_name is not None else '—'}</td>"
            f'<td class="num">{esc(stat.display)}</td>'
            f"<td>{esc(stat.definition)}</td>"
            "</tr>"
        )
    return (
        '<div class="table-scroll" tabindex="0" role="region" aria-label="Evidence sheet">'
        '<table class="evidence-table"><thead><tr><th>Label</th><th>Column</th>'
        "<th>Computed value</th><th>Definition</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def _draft_fields(draft: Draft, settings: Settings) -> str:
    fields: list[str] = [
        '<div class="edit-field"><label for="draft-headline">Headline</label>'
        f'<input id="draft-headline" data-draft-field="headline" type="text" '
        f'maxlength="{settings.max_headline_chars}" autocomplete="off" value="{esc(draft.headline)}">'
        "</div>"
    ]
    for index, paragraph in enumerate(draft.paragraphs):
        fields.append(
            f'<div class="edit-field"><label for="draft-paragraph-{index}">Paragraph '
            f"<span>{index + 1}</span></label>"
            f'<textarea id="draft-paragraph-{index}" data-draft-field="paragraph" '
            f'rows="4" maxlength="{settings.max_paragraph_chars}">{esc(paragraph)}</textarea></div>'
        )
    for index, caveat in enumerate(draft.caveats):
        fields.append(
            f'<div class="edit-field edit-caveat"><label for="draft-caveat-{index}">Caveat '
            f"<span>{index + 1}</span></label>"
            f'<textarea id="draft-caveat-{index}" data-draft-field="caveat" rows="2" '
            f'maxlength="{settings.max_caveat_chars}">{esc(caveat)}</textarea></div>'
        )
    return "".join(fields)


def _generation_mode(generation_mode: str | None, draft_source: str) -> str:
    if generation_mode in {"ollama", "template", "template-empty"}:
        return str(generation_mode)
    lowered = draft_source.lower()
    if "model skipped" in lowered:
        return "template-empty"
    if "no model used" in lowered or "statistics-only" in lowered:
        return "template"
    return "ollama"


def _report_identity(
    snapshot: EvidenceSnapshot, settings: Settings, mode: str
) -> tuple[str, str, str]:
    """Return a short label, a longer explanation, and the visual variant."""

    if mode == "ollama":
        return (
            "Ollama (AI-generated)",
            f"Model <code>{esc(settings.model_name)}</code> · AI-generated wording, "
            "not final until a person approves it.",
            "ai",
        )
    if mode == "template-empty":
        return (
            "Fixed template (model skipped)",
            f"Model <code>{esc(settings.model_name)}</code> not called · empty result.",
            "template",
        )
    return (
        "Fixed template (statistics-only)",
        f"Model <code>{esc(settings.model_name)}</code> not called · deterministic "
        "wording from computed statistics.",
        "template",
    )


def _run_context(
    snapshot: EvidenceSnapshot,
    settings: Settings,
    mode: str,
) -> str:
    method, method_detail, variant = _report_identity(snapshot, settings, mode)
    truncation = snapshot.truncation
    return (
        '<section class="run-context" aria-label="Report context">'
        '<article class="context-card context-dataset">'
        '<span class="context-label">Current dataset</span>'
        f"<strong>{esc(snapshot.database)} / {esc(snapshot.table)}</strong>"
        f'<span class="context-detail">{truncation.rows_shown:,} of '
        f"{truncation.rows_total:,} rows included · {len(snapshot.columns)} columns</span>"
        "</article>"
        f'<article class="context-card context-method is-{variant}">'
        '<span class="context-label">Generation method</span>'
        f"<strong>{esc(method)}</strong>"
        f'<span class="context-detail">{method_detail}</span>'
        "</article>"
        '<article class="context-card context-review">'
        '<span class="context-label">Review status</span>'
        '<strong id="context-status">Awaiting approval</strong>'
        '<span class="context-detail">Human edit and approval are required before export.</span>'
        "</article>"
        "</section>"
    )


def _action_dock(
    snapshot: EvidenceSnapshot,
    request: Any,
    generate_href: str,
) -> str:
    model_disabled = " disabled" if snapshot.truncation.rows_shown == 0 else ""
    return (
        '<div class="action-dock" id="action-dock" role="region" aria-label="Report actions">'
        '<div class="action-dock-inner">'
        '<div class="dock-status"><span class="dock-eyebrow">Report actions</span>'
        '<span id="approval-state" class="approval-state" aria-live="polite">'
        "Not yet approved</span></div>"
        '<div class="dock-group dock-review">'
        '<button type="button" id="edit-toggle" class="btn btn-quiet" '
        'aria-expanded="false" aria-controls="editor-panel">Edit report</button>'
        '<button type="button" id="approve-button" class="btn btn-primary">'
        "Approve wording</button>"
        "</div>"
        f'<form method="post" action="{esc(generate_href)}" class="regenerate-form" '
        'data-regenerate-form>'
        + _csrf_hidden(request)
        + f'<input type="hidden" name="limit" value="{snapshot.limit}">'
        '<button class="btn btn-quiet" type="submit" name="mode" value="model"'
        + model_disabled
        + ' title="'
        + ("Empty results never call the model." if model_disabled else "Ask Ollama for a new draft")
        + '">Regenerate with Ollama</button>'
        '<button class="btn btn-quiet" type="submit" name="mode" value="baseline">'
        "Use template</button>"
        "</form>"
        '<div class="dock-exports"><span class="export-label">Export with evidence sheet '
        "(after approval)</span>"
        '<div class="export-buttons">'
        '<button type="button" id="export-md" data-export="md" class="btn btn-quiet" disabled>Markdown</button>'
        '<button type="button" id="export-html" data-export="html" class="btn btn-quiet" disabled>HTML</button>'
        '<button type="button" id="export-json" data-export="json" class="btn btn-quiet" disabled>JSON</button>'
        "</div></div>"
        "</div></div>"
    )


def render_commentary_page(
    datasette: Any,
    snapshot: EvidenceSnapshot,
    draft: Draft,
    settings: Settings,
    request: Any,
    *,
    draft_source: str,
    draft_source_detail: str,
    saved_evidence_href: str | None = None,
    generate_href: str | None = None,
    generation_mode: str | None = None,
) -> str:
    initial = _reader_preview(draft, snapshot)
    saved_evidence = saved_evidence_href or evidence_url(
        datasette, snapshot.database, snapshot.table, snapshot.limit
    )
    generate = generate_href or generate_url(
        datasette, snapshot.database, snapshot.table
    )
    mode = _generation_mode(generation_mode, draft_source)
    method, _, _ = _report_identity(snapshot, settings, mode)
    if mode == "ollama":
        paper_origin = (
            '<div class="paper-origin is-ai"><span class="paper-origin-tag">AI-generated</span> '
            f"Ollama · model <code>{esc(settings.model_name)}</code></div>"
        )
    elif mode == "template-empty":
        paper_origin = (
            '<div class="paper-origin is-template"><span class="paper-origin-tag">'
            "Fixed template</span> Empty result · model skipped</div>"
        )
    else:
        paper_origin = (
            '<div class="paper-origin is-template"><span class="paper-origin-tag">'
            "Fixed template</span> Statistics-only · no model called</div>"
        )
    token_buttons: list[str] = []
    for stat in snapshot.statistics:
        token_buttons.append(
            '<button type="button" class="token-insert" data-token="'
            + esc(stat.label)
            + '" title="'
            + esc(stat.definition)
            + '"><code>{{'
            + esc(stat.label)
            + "}}</code><span>"
            + esc(stat.display)
            + "</span></button>"
        )
    if draft.caveats:
        caveats_container = (
            '<div id="preview-caveats" class="preview-caveats"><h3>Caveats from the draft</h3><ul>'
            + initial["caveats"]
            + "</ul></div>"
        )
    else:
        caveats_container = '<div id="preview-caveats" class="preview-caveats" hidden></div>'
    body = (
        '<section class="hero hero-compact">'
        '<div class="eyebrow">Editable draft · human approval required</div>'
        "<h1>Read the report first. Edit only if you need to.</h1>"
        f'<p class="lede"><strong>{esc(snapshot.database)} / {esc(snapshot.table)}</strong> · '
        f"Snapshot <code>{esc(snapshot.snapshot_id[:19])}…</code></p>"
        f'<div class="draft-origin"><span class="origin-dot"></span>{esc(draft_source)} '
        f'<span class="origin-detail">{esc(draft_source_detail)}</span></div>'
        "</section>"
        + _facts_ribbon(snapshot)
        + _run_context(snapshot, settings, mode)
        + _notice(snapshot)
        + '<div class="editor-layout" id="editor-layout">'
        '<section class="editor-panel" id="editor-panel" hidden>'
        '<div class="panel-heading"><span class="eyebrow">Step 5 · edit and review</span>'
        "<h2>Edit the report</h2>"
        "<p>Change any wording you like. Keep each figure as a statistic placeholder "
        "such as <code>{{rows.shown}}</code>; the application replaces placeholders "
        "with computed values. Raw numerals are blocked so a number cannot slip in "
        "without evidence.</p></div>"
        + _draft_fields(draft, settings)
        + '<div id="validation-message" class="validation-message" role="status" aria-live="polite">'
        "Checking the draft…</div>"
        '<details class="token-reference" id="token-reference"><summary>'
        f"Insert a computed statistic <span>{len(snapshot.statistics)} placeholders</span></summary>"
        '<p class="token-help">Put the cursor in a field, then choose a placeholder. '
        "The value shown beside it is the value the reader will see.</p>"
        '<div class="token-grid">'
        + "".join(token_buttons)
        + "</div></details></section>"
        '<section class="reader-column" id="reader-column">'
        '<div class="reader-label"><span class="eyebrow">Preview</span>'
        '<span class="reader-hint" id="reader-hint">Review the complete report. '
        "Select Edit report to change wording.</span></div>"
        '<article class="reader-paper" id="reader-preview" aria-live="polite">'
        '<div class="paper-rule"></div>'
        '<div class="paper-kicker">Commentary for the reader</div>'
        + paper_origin
        + f'<h2 id="preview-headline">{initial["headline"]}</h2>'
        f'<div id="preview-paragraphs" class="preview-paragraphs">{initial["paragraphs"]}</div>'
        + caveats_container
        + '<aside class="paper-notice"><div class="paper-notice-kicker">Automatic completeness notice</div>'
        f'<p id="preview-notice">{esc(completeness_notice(snapshot))}</p>'
        '<p class="paper-notice-small">This notice is generated from the snapshot and is '
        "always included in exports. It cannot be edited away.</p></aside>"
        '<div class="paper-footer">Highlighted figures are computed values. Hover any '
        "figure to see the statistic it came from.</div>"
        "</article>"
        f'<p class="back-link"><a href="{esc(saved_evidence)}">← Back to the evidence and definitions</a></p>'
        "</section></div>"
        '<section class="section evidence-sheet-section"><details class="evidence-sheet">'
        "<summary>View the complete evidence sheet used for this commentary</summary>"
        '<p class="section-note">This is the exact statistic set carried by every export. '
        "Raw values are kept here; the reader view substitutes the formatted display value.</p>"
        + _evidence_sheet_table(snapshot)
        + "</details></section>"
        + _action_dock(snapshot, request, generate)
    )
    evidence_payload = snapshot.as_dict(include_preview=True)
    evidence_payload["commentary"] = {
        "mode": mode,
        "method": method,
        "model_name": settings.model_name,
        "model_called": mode == "ollama",
        "draft_source": draft_source,
        "draft_source_detail": draft_source_detail,
    }
    embedded = embed_json(evidence_payload)
    extra = (
        '<script type="application/json" id="evidence-data">'
        + embedded
        + "</script>\n"
        + "<script>"
        + static_text("commentary.js")
        + "</script>"
    )
    return _page(
        title=f"Edit commentary: {snapshot.database} / {snapshot.table}",
        body=body,
        datasette=datasette,
        body_class="commentary-page",
        extra_scripts=extra,
    )


def render_error_page(datasette: Any, title: str, message: str) -> str:
    body = (
        '<section class="hero">'
        '<div class="eyebrow">Request could not be completed</div>'
        f"<h1>{esc(title)}</h1>"
        f'<p class="lede">{esc(message)}</p>'
        f'<div class="hero-actions"><a class="btn btn-primary" href="{esc(_url_path(datasette, "/-/evidence-commentary"))}">'
        "Back to tables</a></div></section>"
    )
    return _page(title=title, body=body, datasette=datasette)
