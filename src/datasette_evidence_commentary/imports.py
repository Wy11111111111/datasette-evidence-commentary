"""Owner-supplied CSV imports kept in a separate, plugin-owned store.

An uploaded file is parsed into a new SQLite database under ``import_dir``.
The plugin never writes to the databases Datasette serves, and an imported
database is never added to Datasette's database list.  Every read of an
imported dataset goes through a separate read-only connection with
``PRAGMA query_only`` enforced.
"""

from __future__ import annotations

import csv
import hmac
import io
import json
import math
import os
import re
import sqlite3
import tempfile
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import python_multipart
from itsdangerous import BadSignature, URLSafeSerializer

from .config import Settings
from .evidence import (
    EvidenceError,
    EvidenceReadError,
    EvidenceTimeout,
    InvalidLimit,
    build_snapshot,
    quote_identifier,
)


IMPORT_SCHEMA = "evidence-commentary-import/v1"
IMPORTED_DATABASE_LABEL = "Imported dataset"
IMPORT_TABLE = "data"
_IMPORT_ID_RE = re.compile(r"[a-f0-9]{32}")
_CSV_EXTENSION = ".csv"
_INTEGER_RE = re.compile(r"[+-]?(?:0|[1-9][0-9]*)")
_FLOAT_RE = re.compile(r"[+-]?(?:(?:0|[1-9][0-9]*)(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
_MAX_NAME_CHARS = 120
_MAX_MULTIPART_OVERHEAD = 65_536


class DatasetImportError(EvidenceError):
    """A safe, user-facing import failure."""

    code = "import_failed"

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.public_message = message
        self.status = status


class UploadTooLarge(DatasetImportError):
    code = "import_too_large"

    def __init__(self, message: str):
        super().__init__(message, status=413)


class UnknownImport(EvidenceError):
    code = "unknown_import"


@dataclass(frozen=True)
class ImportSummary:
    import_id: str
    file_name: str
    label: str
    rows: int
    columns: tuple[str, ...]
    created_at: str
    db_path: Path


def _configured_root(import_dir: str) -> Path:
    return Path(import_dir).expanduser().resolve()


def _clean_file_name(raw: str | None) -> str:
    if not raw:
        raise DatasetImportError("Choose a CSV file to import.")
    name = raw.replace("\\", "/").split("/")[-1]
    name = "".join(
        " " if (ord(ch) < 32 or ord(ch) == 127) else ch
        for ch in name
    ).strip()
    if not name:
        raise DatasetImportError("Choose a CSV file to import.")
    if len(name) > _MAX_NAME_CHARS:
        stem, dot, extension = name.rpartition(".")
        if dot:
            room = _MAX_NAME_CHARS - len(extension) - 1
            name = stem[:room] + "." + extension
        else:
            name = name[:_MAX_NAME_CHARS]
    if not name.lower().endswith(_CSV_EXTENSION):
        raise DatasetImportError("Only CSV files with a .csv extension can be imported.")
    return name


def _label_from_file(name: str) -> str:
    # Keep the .csv suffix in the reader-facing dataset name so an imported
    # table is visibly different from a database table served by Datasette.
    return (name or "imported-data")[:_MAX_NAME_CHARS]


def _normalise_header(raw: str, index: int, seen: set[str]) -> str:
    text = "".join(
        " " if (ord(ch) < 32 or ord(ch) == 127) else ch for ch in str(raw)
    )
    text = " ".join(text.split()).strip()[:_MAX_NAME_CHARS]
    if not text:
        text = f"column_{index}"
    candidate = text
    suffix = 2
    while candidate.casefold() in seen:
        tail = f"_{suffix}"
        candidate = text[: _MAX_NAME_CHARS - len(tail)] + tail
        suffix += 1
    seen.add(candidate.casefold())
    return candidate


def _cell_value(raw: str) -> Any:
    """Conservatively turn plain numbers into numeric values.

    Identifier-like codes (for example ``00123``), infinities, NaN and anything
    else unexpected stay as text.  Text is otherwise kept exactly as supplied.
    """

    stripped = raw.strip()
    if not stripped:
        return None
    if _INTEGER_RE.fullmatch(stripped):
        value = int(stripped)
        if -(2**63) <= value <= 2**63 - 1:
            return value
        return raw
    if (
        _FLOAT_RE.fullmatch(stripped)
        and any(character in stripped for character in ".eE")
    ):
        value = float(stripped)
        if math.isfinite(value):
            return value
    return raw


def parse_csv_bytes(data: bytes, settings: Settings) -> tuple[list[str], list[list[Any]]]:
    if len(data) > settings.max_import_bytes:
        raise UploadTooLarge(
            f"The CSV is larger than the {settings.max_import_bytes:,}-byte import limit."
        )
    if not data.strip():
        raise DatasetImportError("The CSV file is empty.")
    if b"\x00" in data:
        raise DatasetImportError("The CSV contains NUL bytes and cannot be imported.")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as ex:
        raise DatasetImportError("The CSV must be UTF-8 encoded.") from ex
    try:
        csv.field_size_limit(max(131_072, min(len(data) + 1, 2_000_000_000)))
    except (OverflowError, ValueError):
        pass

    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    columns: list[str] | None = None
    seen: set[str] = set()
    rows: list[list[Any]] = []
    try:
        for record in reader:
            if not record or not any(cell.strip() for cell in record):
                continue
            if columns is None:
                if len(record) > settings.max_import_columns:
                    raise DatasetImportError(
                        "The CSV has more columns than the "
                        f"{settings.max_import_columns:,}-column import limit."
                    )
                columns = [
                    _normalise_header(cell, index + 1, seen)
                    for index, cell in enumerate(record)
                ]
                continue
            if len(record) > len(columns):
                raise DatasetImportError(
                    f"CSV row {reader.line_num} has more values than the header."
                )
            if len(rows) >= settings.max_import_rows:
                raise UploadTooLarge(
                    "The CSV has more rows than the "
                    f"{settings.max_import_rows:,}-row import limit."
                )
            padded = list(record) + [""] * (len(columns) - len(record))
            rows.append([_cell_value(cell) for cell in padded])
    except csv.Error as ex:
        raise DatasetImportError("The CSV could not be parsed as comma-separated rows.") from ex

    if columns is None:
        raise DatasetImportError("The CSV needs a header row with at least one column.")
    return columns, rows


def _write_import_database(path: Path, columns: list[str], rows: list[list[Any]]) -> None:
    conn = sqlite3.connect(path)
    try:
        definitions = ", ".join(quote_identifier(column) for column in columns)
        conn.execute(f"CREATE TABLE {quote_identifier(IMPORT_TABLE)} ({definitions})")
        placeholders = ", ".join("?" for _ in columns)
        conn.executemany(
            f"INSERT INTO {quote_identifier(IMPORT_TABLE)} VALUES ({placeholders})",
            rows,
        )
        conn.commit()
    finally:
        conn.close()


def save_imported_csv(
    settings: Settings, file_name: str, data: bytes
) -> ImportSummary:
    clean_name = _clean_file_name(file_name)
    columns, rows = parse_csv_bytes(data, settings)
    root = _configured_root(settings.import_dir)
    import_id = uuid.uuid4().hex
    created_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    summary = ImportSummary(
        import_id=import_id,
        file_name=clean_name,
        label=_label_from_file(clean_name),
        rows=len(rows),
        columns=tuple(columns),
        created_at=created_at,
        db_path=root / f"{import_id}.db",
    )
    manifest_path = root / f"{import_id}.json"
    db_tmp: Path | None = None
    manifest_tmp: Path | None = None
    db_published = False
    manifest_published = False
    try:
        root.mkdir(parents=True, exist_ok=True)
        if not root.is_dir():
            raise OSError("import_dir is not a directory")
        fd, db_tmp_name = tempfile.mkstemp(prefix=f".{import_id}-", suffix=".db.tmp", dir=root)
        os.close(fd)
        db_tmp = Path(db_tmp_name)
        _write_import_database(db_tmp, columns, rows)
        manifest = {
            "schema": IMPORT_SCHEMA,
            "id": import_id,
            "file_name": clean_name,
            "label": summary.label,
            "rows": len(rows),
            "columns": columns,
            "created_at": created_at,
        }
        manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2)
        fd, manifest_tmp_name = tempfile.mkstemp(
            prefix=f".{import_id}-", suffix=".json.tmp", dir=root
        )
        os.close(fd)
        manifest_tmp = Path(manifest_tmp_name)
        manifest_tmp.write_text(manifest_text, encoding="utf-8")
        os.replace(db_tmp, summary.db_path)
        db_tmp = None
        db_published = True
        os.replace(manifest_tmp, manifest_path)
        manifest_tmp = None
        manifest_published = True
    except DatasetImportError:
        raise
    except (OSError, sqlite3.Error) as ex:
        raise DatasetImportError(
            "The CSV could not be stored in the plugin's import directory.", status=500
        ) from ex
    finally:
        for temporary in (db_tmp, manifest_tmp):
            if temporary is not None:
                try:
                    temporary.unlink(missing_ok=True)
                except OSError:
                    pass
        if db_published and not manifest_published:
            try:
                summary.db_path.unlink(missing_ok=True)
            except OSError:
                pass
    return summary


def _manifest_summary(root: Path, import_id: str) -> ImportSummary | None:
    manifest_path = root / f"{import_id}.json"
    db_path = root / f"{import_id}.db"
    try:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(raw, dict) or raw.get("schema") != IMPORT_SCHEMA:
        return None
    if raw.get("id") != import_id or not db_path.is_file():
        return None
    file_name = raw.get("file_name")
    label = raw.get("label")
    created_at = raw.get("created_at")
    columns = raw.get("columns")
    rows = raw.get("rows")
    if (
        not isinstance(file_name, str)
        or not isinstance(label, str)
        or not isinstance(created_at, str)
        or not isinstance(columns, list)
        or not all(isinstance(column, str) for column in columns)
        or not isinstance(rows, int)
        or isinstance(rows, bool)
        or rows < 0
        or not columns
    ):
        return None
    return ImportSummary(
        import_id=import_id,
        file_name=file_name,
        label=label,
        rows=rows,
        columns=tuple(columns),
        created_at=created_at,
        db_path=db_path,
    )


def get_imported_dataset(settings: Settings, import_id: str) -> ImportSummary:
    if not _IMPORT_ID_RE.fullmatch(import_id or ""):
        raise UnknownImport("That imported dataset was not found.")
    summary = _manifest_summary(_configured_root(settings.import_dir), import_id)
    if summary is None:
        raise UnknownImport("That imported dataset was not found.")
    return summary


def list_imports(settings: Settings, limit: int = 12) -> list[ImportSummary]:
    root = _configured_root(settings.import_dir)
    try:
        candidates = list(root.glob("*.json"))
    except OSError:
        return []
    summaries: list[ImportSummary] = []
    for path in candidates:
        import_id = path.stem
        if not _IMPORT_ID_RE.fullmatch(import_id):
            continue
        summary = _manifest_summary(root, import_id)
        if summary is not None:
            summaries.append(summary)
    summaries.sort(key=lambda item: (item.created_at, item.import_id), reverse=True)
    return summaries[:limit]


def load_imported_snapshot(
    settings: Settings,
    import_id: str,
    *,
    limit: int,
    max_limit: int,
    max_cell_chars: int = 160,
    read_timeout_seconds: float = 3.0,
):
    summary = get_imported_dataset(settings, import_id)
    if limit < 1 or limit > max_limit:
        raise InvalidLimit("limit is outside the configured range")
    try:
        uri = summary.db_path.resolve().as_uri() + "?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
    except (OSError, sqlite3.Error) as ex:
        raise EvidenceReadError("The imported dataset could not be opened") from ex
    deadline = time.monotonic() + read_timeout_seconds
    conn.set_progress_handler(lambda: 1 if time.monotonic() > deadline else 0, 5000)
    try:
        conn.execute("PRAGMA query_only=ON")
        if not conn.execute("PRAGMA query_only").fetchone()[0]:
            raise EvidenceReadError("Refusing to read without SQLite query_only mode")
        conn.execute("BEGIN")
        quoted = quote_identifier(IMPORT_TABLE)
        total = int(conn.execute(f"SELECT COUNT(*) FROM {quoted}").fetchone()[0])
        cursor = conn.execute(f"SELECT * FROM {quoted} LIMIT ?", (limit,))
        columns = [description[0] for description in cursor.description or []]
        rows = cursor.fetchall()
        conn.rollback()
    except sqlite3.OperationalError as ex:
        if "interrupted" in str(ex).lower():
            raise EvidenceTimeout("The imported dataset took too long to read") from ex
        raise EvidenceReadError("The imported dataset could not be read") from ex
    except sqlite3.DatabaseError as ex:
        raise EvidenceReadError("The imported dataset could not be read") from ex
    finally:
        conn.set_progress_handler(None, 0)
        conn.close()

    return build_snapshot(
        database=IMPORTED_DATABASE_LABEL,
        table=summary.label,
        limit=limit,
        columns=columns,
        rows=rows,
        rows_total=total,
        max_cell_chars=max_cell_chars,
    )


async def read_csv_upload(
    request: Any, settings: Settings, signing_secret: str | bytes | None = None
) -> tuple[str, bytes]:
    """Read one bounded multipart CSV upload from a Datasette request."""

    content_type = request.headers.get("content-type", "")
    if not content_type.lower().startswith("multipart/form-data"):
        raise DatasetImportError("Choose a CSV file in the upload form.")
    hard_limit = settings.max_import_bytes + _MAX_MULTIPART_OVERHEAD
    declared = request.headers.get("content-length")
    if declared:
        try:
            declared_length = int(declared)
        except ValueError as ex:
            raise DatasetImportError("The upload length could not be read.") from ex
        if declared_length > hard_limit:
            raise UploadTooLarge(
                f"The upload is larger than the {settings.max_import_bytes:,}-byte CSV limit."
            )
    body = bytearray()
    while True:
        message = await request.receive()
        if message.get("type") == "http.disconnect":
            raise DatasetImportError("The upload was interrupted.", status=400)
        if message.get("type") != "http.request":
            continue
        body.extend(message.get("body", b""))
        if len(body) > hard_limit:
            raise UploadTooLarge(
                f"The upload is larger than the {settings.max_import_bytes:,}-byte CSV limit."
            )
        if not message.get("more_body", False):
            break

    upload: dict[str, Any] = {
        "found": False,
        "file_name": None,
        "data": None,
        "csrf_token": None,
    }

    def on_field(field: Any) -> None:
        field_name = field.field_name
        if isinstance(field_name, bytes):
            field_name = field_name.decode("latin-1", "replace")
        if field_name == "csrftoken":
            upload["csrf_token"] = field.value.decode("utf-8", "replace")

    def on_file(file: Any) -> None:
        field_name = file.field_name
        if isinstance(field_name, bytes):
            field_name = field_name.decode("latin-1", "replace")
        if field_name != "file":
            return
        if upload["found"]:
            raise DatasetImportError("Upload one CSV file at a time.")
        stream = file.file_object
        try:
            stream.seek(0)
            payload = stream.read(settings.max_import_bytes + 1)
        finally:
            try:
                file.close()
            except Exception:
                pass
        if len(payload) > settings.max_import_bytes:
            raise UploadTooLarge(
                f"The CSV is larger than the {settings.max_import_bytes:,}-byte import limit."
            )
        if not payload.strip():
            raise DatasetImportError("The CSV file is empty.")
        raw_name = file.file_name
        if isinstance(raw_name, bytes):
            raw_name = raw_name.decode("utf-8", "replace")
        upload["found"] = True
        upload["file_name"] = raw_name
        upload["data"] = payload

    headers = {
        "Content-Type": content_type,
        "Content-Length": str(len(body)),
    }
    try:
        python_multipart.parse_form(
            headers,
            io.BytesIO(bytes(body)),
            on_field=on_field,
            on_file=on_file,
        )
    except DatasetImportError:
        raise
    except Exception as ex:
        raise DatasetImportError("The upload form could not be parsed.") from ex
    # Datasette skips its built-in multipart CSRF parser for this one route
    # because asgi-csrf and newer python-multipart releases are not compatible.
    # Perform the same signed double-submit check here before storing anything.
    cookie_token = request.cookies.get("ds_csrftoken", "")
    form_token = upload["csrf_token"] or ""
    valid = bool(
        signing_secret
        and cookie_token
        and hmac.compare_digest(form_token, cookie_token)
    )
    if valid:
        try:
            URLSafeSerializer(signing_secret).loads(cookie_token, "csrftoken")
        except BadSignature:
            valid = False
    if not valid:
        raise DatasetImportError(
            "The security token was missing or invalid. Reload the page and try the upload again.",
            status=403,
        )
    if not upload["found"]:
        raise DatasetImportError("Choose a CSV file to import.")
    return upload["file_name"], upload["data"]
