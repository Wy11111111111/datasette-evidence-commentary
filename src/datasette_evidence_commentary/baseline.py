"""The statistics-only baseline.

The baseline uses the same immutable snapshot and the same placeholder
substitution as a model draft, but every sentence is assembled deterministically
from template text.  It never contacts a model.
"""

from __future__ import annotations

from .evidence import EvidenceSnapshot
from .model import Draft


_ORDINALS = (
    "first",
    "second",
    "third",
    "fourth",
    "fifth",
    "sixth",
    "seventh",
    "eighth",
    "ninth",
    "tenth",
    "eleventh",
    "twelfth",
)


def _ordinal(index: int) -> str:
    return _ORDINALS[index] if index < len(_ORDINALS) else "next"


def _token(label: str) -> str:
    return "{{" + label + "}}"


def baseline_draft(snapshot: EvidenceSnapshot) -> Draft:
    """Build a plain, fully computed statistics summary with no model call."""

    facts = snapshot.facts
    shown = snapshot.truncation.rows_shown
    headline = "Statistics-only summary: {{rows.shown}} of {{rows.total}} rows"
    if shown == 0:
        paragraphs = [
            "This result has {{rows.shown}} displayed rows. The preview contains "
            "{{columns.count}} columns, of which {{columns.numeric}} qualify as "
            "numeric. No column value statistics can be interpreted from an empty "
            "result."
        ]
        return Draft(headline=headline, paragraphs=tuple(paragraphs), caveats=())

    intro = (
        "The preview includes {{rows.shown}} of the source's {{rows.total}} rows "
        "across {{columns.count}} columns; {{columns.numeric}} columns qualify as "
        "numeric."
    )
    if snapshot.truncation.is_truncated:
        intro += (
            " Because {{rows.omitted}} rows are outside the preview, every column "
            "statistic describes only the displayed rows."
        )
    paragraphs = [intro]
    for index, column_name in enumerate(snapshot.columns):
        slug = f"c{index + 1:02d}"
        non_null_label = f"{slug}.non_null"
        if non_null_label not in facts:
            continue
        is_numeric = f"{slug}.min" in facts and f"{slug}.max" in facts
        if is_numeric:
            pieces: list[str] = []
            pieces.append(f"the minimum is {_token(slug + '.min')}")
            pieces.append(f"the maximum is {_token(slug + '.max')}")
            if f"{slug}.mean" in facts:
                pieces.append(f"the mean is {_token(slug + '.mean')}")
            if f"{slug}.median" in facts:
                pieces.append(f"the median is {_token(slug + '.median')}")
            sentence = (
                f"The {_ordinal(index)} column is numeric. Among its "
                f"{_token(slug + '.non_null')} non-NULL values, "
                + _join_clauses(pieces)
                + ". "
                f"It has {_token(slug + '.null')} NULL values and "
                f"{_token(slug + '.distinct')} distinct non-NULL values in the displayed rows."
            )
            paragraphs.append(sentence)
        else:
            paragraphs.append(
                f"The {_ordinal(index)} column is not classified as numeric. "
                f"It has {_token(slug + '.non_null')} non-NULL values, "
                f"{_token(slug + '.null')} NULL values and "
                f"{_token(slug + '.distinct')} distinct non-NULL values among displayed rows."
            )
    return Draft(headline=headline, paragraphs=tuple(paragraphs), caveats=())


def _join_clauses(clauses: list[str]) -> str:
    if not clauses:
        return ""
    if len(clauses) == 1:
        return clauses[0]
    return ", ".join(clauses[:-1]) + " and " + clauses[-1]
