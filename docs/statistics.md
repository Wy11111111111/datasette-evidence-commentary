# Statistics: stable labels and definitions

Statistics are computed in Python from rows actually included in the snapshot.
`rows.shown` and `rows.total` are read in the same SQLite transaction, so
`rows.omitted = rows.total - rows.shown`.

## Global labels

| Label | Meaning | Definition shown to the reader |
| --- | --- | --- |
| `rows.shown` | Displayed rows included in all column statistics | Number of rows included in this preview and in every column statistic below. |
| `rows.total` | All rows in the source table/view when read | Number of rows in the source table or view when this snapshot was read. |
| `rows.omitted` | Rows not included | Rows in the source that are not represented in this preview: rows.total minus rows.shown. |
| `columns.count` | Width of the displayed result | Number of columns in the displayed result. |
| `columns.numeric` | Numeric columns | Number of columns classified as numeric: every non-NULL displayed value is a finite number. |

## Per-column labels

Columns are labelled by **one-based position** in the result: `c01` is the first
column, `c02` the second, and so on. This is stable for a given result shape
regardless of value formatting. The human column name is included separately in
the definition and in the evidence sheet. Labels themselves never depend on a
potentially hostile column name.

For every column `cNN`:

| Suffix | Meaning | Definition |
| --- | --- | --- |
| `.non_null` | Count of displayed rows where the value is not NULL | Number of displayed rows in which this column is not NULL. |
| `.null` | Count of displayed rows where the value is NULL | Number of displayed rows in which this column is NULL. |
| `.distinct` | Unique stored non-NULL values | Number of different non-NULL stored values among displayed rows. BLOBs compare by exact bytes; other values compare by Python equality. |

Only when **every non-NULL displayed value is a finite int/float** and there is
at least one such value, the column is numeric and these are added:

| Suffix | Meaning | Definition |
| --- | --- | --- |
| `.min` | Smallest non-NULL number | Smallest non-NULL numeric value among displayed rows. |
| `.max` | Largest non-NULL number | Largest non-NULL numeric value among displayed rows. |
| `.mean` | Arithmetic average | Arithmetic average of the non-NULL numeric values among displayed rows. |
| `.median` | Middle of sorted values | Middle value of the sorted non-NULL numeric values; the mean of the two middle values when count is even. |

Columns with mixed numeric and text values, zero non-NULL values, all NULLs, or
non-finite values are **not** given value statistics. No mean is invented for an
empty or non-numeric column. A numeric identifier column is still numeric in
this mechanical classification; interpreting its mean as meaningful is a
separate judgment that the baseline avoids and the evaluation flags.

## Display and raw values

- Integer display values are exact with thousands separators.
- Non-integer display values use at most four decimal places in the ordinary
  range, and four significant figures below one or at/above ten million.
- The evidence JSON keeps the raw `value` alongside formatted `display`.
- Preview cells are cut to the configured display width; statistics are
  calculated from the stored values (or full BLOBs) for the displayed rows.
- BLOB/byte cells are represented in the preview by length and a short SHA-256
  digest; the model never receives them.

## Placeholder protocol

Canonical reader/editor syntax: `{{rows.shown}}`, `{{c04.mean}}`.

The Ollama prompt shows each statistic's value as a square-bracket handle
`[c04.mean]`. The validator accepts that preferred model syntax, verifies the
label is in the exact allow-list actually sent, and normalises it to the
canonical double-brace form in the editable draft. Any other brace/bracket-like
label, an unlisted label, or any Unicode numeric character outside accepted
placeholders rejects the draft.

The automatic completeness notice is a separate, non-removable field generated
from the snapshot. It is appended to every reader view and export whether or not
the model remembered to discuss truncation.
