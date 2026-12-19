"""Bounded, read-only extraction and deterministic statistics.

This module is deliberately independent of Datasette's request layer.  It can
be unit-tested with plain Python values, while :func:`load_snapshot` is the only
function that touches a database.  That function opens its *own* SQLite
connection in read-only mode, turns on ``PRAGMA query_only``, and never calls a
write API.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import sqlite3
import time
from dataclasses import dataclass
from typing import Any, Iterable, Sequence


SCHEMA_VERSION = "evidence-commentary/v1"


class EvidenceError(Exception):
    """Base class for expected evidence failures."""

    code = "evidence_error"


class UnknownDatabase(EvidenceError):
    code = "unknown_database"


class UnknownTable(EvidenceError):
    code = "unknown_table"


class InvalidLimit(EvidenceError):
    code = "invalid_limit"


class InvalidMode(EvidenceError):
    code = "invalid_mode"


class EvidenceTimeout(EvidenceError):
    code = "evidence_timeout"


class UnsupportedDatabase(EvidenceError):
    code = "unsupported_database"


class EvidenceReadError(EvidenceError):
    code = "evidence_read_error"


def quote_identifier(identifier: str) -> str:
    """Quote an SQLite identifier without ever treating it as SQL syntax."""

    if "\x00" in identifier:
        raise EvidenceReadError("SQLite identifiers cannot contain NUL characters")
    return '"' + identifier.replace('"', '""') + '"'


def parse_limit(raw: Any, default_limit: int, max_limit: int) -> int:
    """Parse a reader-supplied row limit and clamp it to the configured ceiling."""

    if raw is None or raw == "":
        return min(default_limit, max_limit)
    if isinstance(raw, bool):
        raise InvalidLimit("limit must be a positive whole number")
    if isinstance(raw, int):
        value = raw
    else:
        text = str(raw).strip()
        if not text or not text.isascii() or not text.isdigit():
            raise InvalidLimit("limit must be a positive whole number")
        value = int(text)
    if value < 1:
        raise InvalidLimit("limit must be a positive whole number")
    return min(value, max_limit)


def format_number(value: int | float) -> str:
    """Format a computed value for readers without locale-dependent behaviour.

    Integers are exact with thousands separators.  Floats use at most four
    decimal places in the ordinary range and four significant figures for very
    large or very small magnitudes.  The evidence JSON also carries the raw
    value so downstream work never has to reverse the display rounding.
    """

    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return f"{value:,}"
    if not math.isfinite(value):
        raise ValueError("statistics must be finite")
    if value == 0:
        return "0"
    magnitude = abs(value)
    if magnitude >= 10_000_000 or magnitude < 1:
        return format(value, ".4g")
    rendered = f"{value:,.4f}".rstrip("0").rstrip(".")
    return rendered or "0"


def _is_finite_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


@dataclass(frozen=True)
class Statistic:
    label: str
    value: int | float
    display: str
    definition: str
    column_index: int | None
    column_name: str | None
    stat: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "label": self.label,
            "value": self.value,
            "display": self.display,
            "definition": self.definition,
            "column_index": self.column_index,
            "column_name": self.column_name,
            "stat": self.stat,
        }


@dataclass(frozen=True)
class PreviewRow:
    cells: tuple[str, ...]
    nulls: tuple[bool, ...]


@dataclass(frozen=True)
class Truncation:
    is_truncated: bool
    rows_shown: int
    rows_total: int
    rows_omitted: int


@dataclass(frozen=True)
class EvidenceSnapshot:
    database: str
    table: str
    limit: int
    columns: tuple[str, ...]
    preview_rows: tuple[PreviewRow, ...]
    statistics: tuple[Statistic, ...]
    truncation: Truncation
    generated_at: str
    snapshot_id: str

    @property
    def facts(self) -> dict[str, Statistic]:
        return {item.label: item for item in self.statistics}

    @property
    def labels(self) -> frozenset[str]:
        return frozenset(self.facts)

    def _core_dict(self) -> dict[str, Any]:
        return {
            "schema_version": SCHEMA_VERSION,
            "source": {"database": self.database, "table": self.table},
            "limit": self.limit,
            "columns": list(self.columns),
            "statistics": [item.as_dict() for item in self.statistics],
            "truncation": {
                "is_truncated": self.truncation.is_truncated,
                "rows_shown": self.truncation.rows_shown,
                "rows_total": self.truncation.rows_total,
                "rows_omitted": self.truncation.rows_omitted,
            },
            "snapshot_id": self.snapshot_id,
            "generated_at": self.generated_at,
        }

    def as_dict(self, *, include_preview: bool = True) -> dict[str, Any]:
        data = self._core_dict()
        if include_preview:
            data["preview"] = {
                "rows": [
                    {"cells": list(row.cells), "nulls": list(row.nulls)}
                    for row in self.preview_rows
                ]
            }
        data["completeness_notice"] = completeness_notice(self)
        return data


def _column_slug(index: int) -> str:
    return f"c{index + 1:02d}"


def _blob_preview(value: bytes) -> str:
    digest = hashlib.sha256(value).hexdigest()[:12]
    return f"[BLOB · {len(value):,} bytes · sha256:{digest}]"


def _preview_cell(value: Any, max_chars: int) -> tuple[str, bool]:
    """Return safe, display-only text and whether the stored value is NULL."""

    if value is None:
        return "NULL", True
    if isinstance(value, bytes):
        text = _blob_preview(value)
    elif isinstance(value, float):
        if math.isfinite(value):
            text = format_number(value)
        else:
            text = "Infinity" if value > 0 else "−Infinity"
    else:
        text = str(value)
    # Preview text is untrusted.  It is escaped as HTML later and is never sent
    # to the model.  Replace control characters so copied exports stay readable.
    text = "".join(" " if (ord(ch) < 32 and ch not in "\t\n\r") else ch for ch in text)
    if len(text) > max_chars:
        text = text[: max_chars - 1] + "…"
    return text, False


def _distinct_key(value: Any) -> Any:
    # All values SQLite returns for the supported storage classes are hashable.
    if isinstance(value, (bytes, str, int, float)) or value is None:
        return value
    return repr(value)


def build_snapshot(
    *,
    database: str,
    table: str,
    limit: int,
    columns: Sequence[str],
    rows: Iterable[Sequence[Any]],
    rows_total: int,
    max_cell_chars: int = 160,
    generated_at: str | None = None,
) -> EvidenceSnapshot:
    """Build a deterministic snapshot from bounded rows and a total count.

    ``rows`` must contain no more than ``limit`` rows.  ``rows_total`` is the
    count in the source at the same read snapshot.  The caller is responsible
    for those invariants; :func:`load_snapshot` enforces them in SQLite.
    """

    if limit < 1:
        raise ValueError("limit must be positive")
    if rows_total < 0:
        raise ValueError("rows_total must not be negative")
    column_names = tuple(str(column) for column in columns)
    materialised = [tuple(row) for row in rows]
    if len(materialised) > limit:
        raise ValueError("rows exceed the configured limit")
    for row in materialised:
        if len(row) != len(column_names):
            raise ValueError("row width does not match columns")
    if len(materialised) > rows_total:
        raise ValueError("rows_shown cannot exceed rows_total in one snapshot")

    shown = len(materialised)
    width = len(column_names)
    omitted = rows_total - shown
    preview_rows = tuple(
        PreviewRow(
            cells=tuple(_preview_cell(value, max_cell_chars)[0] for value in row),
            nulls=tuple(value is None for value in row),
        )
        for row in materialised
    )

    column_values = [
        [row[index] for row in materialised] for index in range(width)
    ]
    col_info: list[dict[str, Any]] = []
    for index, values in enumerate(column_values):
        slug = _column_slug(index)
        name = column_names[index]
        nonnull = [value for value in values if value is not None]
        distinct = len({_distinct_key(value) for value in nonnull})
        is_numeric = bool(nonnull) and all(_is_finite_number(v) for v in nonnull)
        col_info.append(
            {
                "index": index,
                "slug": slug,
                "name": name,
                "values": values,
                "nonnull": len(nonnull),
                "null": shown - len(nonnull),
                "distinct": distinct,
                "is_numeric": is_numeric,
                "numeric_values": nonnull if is_numeric else [],
            }
        )
    numeric_columns = sum(1 for item in col_info if item["is_numeric"])

    def add(
        label: str,
        value: int | float,
        definition: str,
        *,
        column_index: int | None = None,
        column_name: str | None = None,
        stat: str,
    ) -> None:
        if not _is_finite_number(value):
            raise ValueError(f"statistic {label} is not a finite number")
        stats.append(
            Statistic(
                label=label,
                value=value,
                display=format_number(value),
                definition=definition,
                column_index=column_index,
                column_name=column_name,
                stat=stat,
            )
        )

    stats: list[Statistic] = []
    add(
        "rows.shown",
        shown,
        "Number of rows included in this preview and in every column statistic below.",
        stat="rows_shown",
    )
    add(
        "rows.total",
        rows_total,
        "Number of rows in the source table or view when this snapshot was read.",
        stat="rows_total",
    )
    add(
        "rows.omitted",
        omitted,
        "Rows in the source that are not represented in this preview: rows.total minus rows.shown.",
        stat="rows_omitted",
    )
    add(
        "columns.count",
        width,
        "Number of columns in the displayed result.",
        stat="columns_count",
    )
    add(
        "columns.numeric",
        numeric_columns,
        "Number of columns classified as numeric: every non-NULL displayed value is a finite number.",
        stat="columns_numeric",
    )

    for info in col_info:
        index = info["index"]
        slug = info["slug"]
        name = info["name"]
        prefix = f"Column {slug} ({name!r})"
        add(
            f"{slug}.non_null",
            info["nonnull"],
            f"{prefix}: number of displayed rows in which this column is not NULL.",
            column_index=index,
            column_name=name,
            stat="non_null",
        )
        add(
            f"{slug}.null",
            info["null"],
            f"{prefix}: number of displayed rows in which this column is NULL.",
            column_index=index,
            column_name=name,
            stat="null",
        )
        add(
            f"{slug}.distinct",
            info["distinct"],
            f"{prefix}: number of different non-NULL stored values among displayed rows. "
            "Values are compared by exact bytes for BLOBs and by Python equality otherwise.",
            column_index=index,
            column_name=name,
            stat="distinct",
        )
        if not info["is_numeric"]:
            continue
        numeric_values: list[int | float] = info["numeric_values"]
        count = len(numeric_values)
        low = min(numeric_values)
        high = max(numeric_values)
        add(
            f"{slug}.min",
            low,
            f"{prefix}: smallest non-NULL numeric value among displayed rows.",
            column_index=index,
            column_name=name,
            stat="min",
        )
        add(
            f"{slug}.max",
            high,
            f"{prefix}: largest non-NULL numeric value among displayed rows.",
            column_index=index,
            column_name=name,
            stat="max",
        )
        try:
            mean = math.fsum(float(value) for value in numeric_values) / count
        except (OverflowError, ValueError):
            mean = math.nan
        if math.isfinite(mean):
            add(
                f"{slug}.mean",
                mean,
                f"{prefix}: arithmetic average of the non-NULL numeric values among displayed rows.",
                column_index=index,
                column_name=name,
                stat="mean",
            )
        try:
            median_value = median_value_of(numeric_values)
        except (OverflowError, ValueError):
            median_value = math.nan
        if math.isfinite(median_value):
            add(
                f"{slug}.median",
                median_value,
                f"{prefix}: middle value of the sorted non-NULL numeric values; the mean of the two middle values when the count is even.",
                column_index=index,
                column_name=name,
                stat="median",
            )

    truncation = Truncation(
        is_truncated=omitted > 0,
        rows_shown=shown,
        rows_total=rows_total,
        rows_omitted=omitted,
    )
    core = {
        "schema_version": SCHEMA_VERSION,
        "source": {"database": database, "table": table},
        "limit": limit,
        "columns": list(column_names),
        "statistics": [item.as_dict() for item in stats],
        "truncation": truncation.__dict__,
    }
    snapshot_id = "sha256:" + hashlib.sha256(
        json.dumps(core, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
    ).hexdigest()
    stamp = generated_at or dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    return EvidenceSnapshot(
        database=database,
        table=table,
        limit=limit,
        columns=column_names,
        preview_rows=preview_rows,
        statistics=tuple(stats),
        truncation=truncation,
        generated_at=stamp,
        snapshot_id=snapshot_id,
    )


def median_value_of(values: Sequence[int | float]) -> int | float:
    """Median, preserving an integral middle value without float rounding."""

    ordered = sorted(values)
    count = len(ordered)
    if count == 0:
        raise ValueError("median requires at least one value")
    middle = count // 2
    if count % 2:
        return ordered[middle]
    return (float(ordered[middle - 1]) + float(ordered[middle])) / 2.0


def completeness_notice(snapshot: EvidenceSnapshot) -> str:
    """A non-removable, application-generated completeness notice."""

    t = snapshot.truncation
    if t.rows_shown == 0 and t.rows_total == 0:
        return (
            "No rows were returned for this result. The column statistics are "
            "empty counts and no conclusions about missing data can be drawn."
        )
    if t.rows_shown == 0:
        return (
            f"No rows were included in this preview, although the source contains "
            f"{t.rows_total:,} rows. Do not draw conclusions from this empty preview."
        )
    if t.is_truncated:
        omitted_phrase = (
            f"{t.rows_omitted:,} row is not represented"
            if t.rows_omitted == 1
            else f"{t.rows_omitted:,} rows are not represented"
        )
        return (
            f"Incomplete result: this commentary uses only {t.rows_shown:,} displayed "
            f"rows. The source has {t.rows_total:,} rows, so {omitted_phrase} "
            "in any column statistic."
        )
    return (
        f"Complete preview: all {t.rows_shown:,} rows in the source were included "
        "in the column statistics."
    )


def load_snapshot(
    datasette: Any,
    database: str,
    table: str,
    *,
    limit: int,
    max_limit: int,
    max_cell_chars: int = 160,
    read_timeout_seconds: float = 3.0,
) -> EvidenceSnapshot:
    """Read a bounded table preview and return its evidence snapshot.

    A fresh SQLite connection is opened with ``db.connect(write=False)``.
    Datasette's implementation uses ``mode=ro`` for mutable files and
    ``immutable=1`` for immutable files.  ``PRAGMA query_only`` is set here as a
    second guard.  Both the count and the row read share one read transaction,
    so the truncation arithmetic is internally consistent.
    """

    if limit < 1 or limit > max_limit:
        raise InvalidLimit("limit is outside the configured range")
    db = datasette.databases.get(database)
    if db is None:
        raise UnknownDatabase(f"Database {database!r} was not found")
    if getattr(db, "path", None) is None:
        raise UnsupportedDatabase("Evidence previews require a file-backed database")
    if db.is_memory and getattr(db, "memory_name", None) is None:
        raise UnsupportedDatabase("A private in-memory database cannot be read separately")

    conn = db.connect(write=False)
    deadline = time.monotonic() + read_timeout_seconds
    conn.set_progress_handler(lambda: 1 if time.monotonic() > deadline else 0, 5000)
    try:
        conn.execute("PRAGMA query_only=ON")
        query_only = conn.execute("PRAGMA query_only").fetchone()[0]
        if not query_only:
            raise EvidenceReadError("Refusing to read without SQLite query_only mode")
        conn.execute("BEGIN")
        found = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type IN ('table', 'view') AND name = ? COLLATE NOCASE",
            (table,),
        ).fetchone()
        if found is None or str(found[0]).lower().startswith("sqlite_"):
            raise UnknownTable(f"Table or view {table!r} was not found")
        actual_table = str(found[0])
        quoted = quote_identifier(actual_table)
        total = int(conn.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0])
        cursor = conn.execute(f"SELECT * FROM {quoted} LIMIT ?", (limit,))
        columns = [description[0] for description in cursor.description or []]
        rows = cursor.fetchall()
        conn.rollback()
    except sqlite3.OperationalError as ex:
        if "interrupted" in str(ex).lower():
            raise EvidenceTimeout("The database took too long to read") from ex
        raise EvidenceReadError("The database could not be read") from ex
    except sqlite3.DatabaseError as ex:
        raise EvidenceReadError("The database could not be read") from ex
    finally:
        conn.set_progress_handler(None, 0)
        conn.close()

    return build_snapshot(
        database=database,
        table=actual_table,
        limit=limit,
        columns=columns,
        rows=rows,
        rows_total=total,
        max_cell_chars=max_cell_chars,
    )


def list_visible_sources(datasette: Any) -> list[tuple[str, list[str]]]:
    """List tables/views in file-backed databases using read-only connections."""

    result: list[tuple[str, list[str]]] = []
    for name, db in datasette.databases.items():
        if getattr(db, "path", None) is None:
            continue
        try:
            conn = db.connect(write=False)
        except Exception:
            continue
        try:
            conn.execute("PRAGMA query_only=ON")
            if not conn.execute("PRAGMA query_only").fetchone()[0]:
                continue
            rows = conn.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type IN ('table', 'view') AND name NOT LIKE 'sqlite_%' "
                "ORDER BY name COLLATE NOCASE"
            ).fetchall()
            result.append((name, [str(row[0]) for row in rows]))
        except sqlite3.DatabaseError:
            continue
        finally:
            conn.close()
    return result
