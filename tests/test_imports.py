from __future__ import annotations

import pytest

from datasette_evidence_commentary.config import Settings
from datasette_evidence_commentary.imports import (
    DatasetImportError,
    UploadTooLarge,
    parse_csv_bytes,
)


def test_csv_parser_normalises_headers_and_converts_only_plain_numbers():
    data = (
        "\ufeffName, name, ,Score, Code\n"
        " Alice ,4.5,text,-2.5e3,00123\n"
        "Bob,00123,text,NaN,Infinity\n"
        ",0,,+7,00\n"
        "\n"
    ).encode("utf-8")
    columns, rows = parse_csv_bytes(data, Settings())
    assert columns == ["Name", "name_2", "column_3", "Score", "Code"]
    assert rows == [
        [" Alice ", 4.5, "text", -2500.0, "00123"],
        ["Bob", "00123", "text", "NaN", "Infinity"],
        [None, 0, None, 7, "00"],
    ]


def test_csv_parser_handles_quoted_commas_newlines_and_short_rows():
    columns, rows = parse_csv_bytes(
        b'a,b,c\n"line, one",2\n"line\nbreak",3,4\n', Settings()
    )
    assert columns == ["a", "b", "c"]
    assert rows == [["line, one", 2, None], ["line\nbreak", 3, 4]]


def test_csv_parser_rejects_malformed_headers_and_wide_rows():
    with pytest.raises(DatasetImportError, match="more values than the header"):
        parse_csv_bytes(b"a,b\n1,2,3\n", Settings())
    with pytest.raises(DatasetImportError, match="2-column import limit"):
        parse_csv_bytes(b"a,b,c\n1,2,3\n", Settings(max_import_columns=2))
    with pytest.raises(DatasetImportError, match="UTF-8"):
        parse_csv_bytes(b"a,b\n\xff\xfe", Settings())
    with pytest.raises(DatasetImportError, match="NUL"):
        parse_csv_bytes(b"a,b\n1,\x00\n", Settings())
    with pytest.raises(DatasetImportError, match="empty"):
        parse_csv_bytes(b"   \n\n", Settings())
    with pytest.raises(DatasetImportError, match="parsed"):
        parse_csv_bytes(b'a,b\n"unfinished,2\n', Settings())


def test_csv_parser_enforces_row_and_byte_limits():
    with pytest.raises(UploadTooLarge, match="1-row import limit"):
        parse_csv_bytes(b"a\n1\n2\n", Settings(max_import_rows=1))
    with pytest.raises(UploadTooLarge, match="1,000-byte import limit"):
        parse_csv_bytes(b"a\n" + (b"x" * 1000) + b"\n", Settings(max_import_bytes=1000))
    assert parse_csv_bytes(b"a,b\n", Settings()) == (["a", "b"], [])
