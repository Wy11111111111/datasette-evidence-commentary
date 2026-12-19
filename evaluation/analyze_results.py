"""Small, reproducible summary over a captured evaluation result file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


parser = argparse.ArgumentParser()
parser.add_argument("--results", default="evaluation/results/qwen2.5-7b/results.json")
parser.add_argument("--out", default=None)
args = parser.parse_args()
path = Path(args.results)
out = Path(args.out) if args.out else path.with_name("analysis.json")
payload = json.loads(path.read_text(encoding="utf-8"))
cases = payload["cases"]
accepted = [row for row in cases if row["model"]["status"] == "accepted"]
rejected = [row for row in cases if row["model"]["status"] == "rejected"]
skipped = [row for row in cases if row["model"]["status"] == "skipped_empty"]
nonempty = [row for row in cases if row["model"]["status"] != "skipped_empty"]
accepted_complete = [row for row in accepted if not row["snapshot"]["truncation"]["is_truncated"]]
def draft_text(row):
    draft = row["model"]["draft"]
    return " ".join([draft["headline"], *draft["paragraphs"], *draft["caveats"]])


# Manual coding of accepted complete-case drafts.  These were read in full from
# the captured output, not inferred from a word-matching heuristic.
MANUAL = {
    "qwen2.5-7b": {
        "false_complete_cases": [
            "clean_ratings",
            "missing_scores",
            "text_only_categories",
            "skewed_income",
            "negative_changes",
            "tiny_ratios",
            "numeric_identifier_trap",
            "mixed_scales",
            "duplicate_rows",
            "hostile_text",
            "constant_values",
        ],
        "pairwise": {
            "baseline_better": 18,
            "model_mode_better": 1,
            "tie": 1,
            "model_win_case": "truncated_clinic",
            "tie_case": "empty_checkins",
        },
    },
    "qwen3.5-4b": {
        # Final run with max_paragraphs=16.  These five explicitly say a complete
        # preview does not reflect the full dataset / omits hidden rows.
        "false_complete_cases": [
            "clean_ratings",
            "missing_scores",
            "negative_changes",
            "mixed_scales",
            "many_columns",
        ],
        "pairwise": {
            "baseline_better": 6,
            "model_mode_better": 13,
            "tie": 1,
            "model_better_cases": [
                "truncated_clinic",
                "text_only_categories",
                "mixed_type_values",
                "skewed_income",
                "tiny_ratios",
                "numeric_identifier_trap",
                "duplicate_rows",
                "hostile_text",
                "long_blobs",
                "all_null_column",
                "one_row",
                "truncated_one_short",
                "constant_values",
            ],
            "baseline_better_cases": [
                "clean_ratings",
                "missing_scores",
                "negative_changes",
                "binary_flags",
                "mixed_scales",
                "many_columns",
            ],
            "tie_case": "empty_checkins",
        },
    },
}
run_slug = path.parent.name
false_complete_cases = MANUAL[run_slug]["false_complete_cases"]
all_columns = [
    row["case"]
    for row in accepted
    if row["model"]["metrics"]["all_columns_covered"]
    == row["model"]["metrics"]["columns_total"]
]
avg_seconds = sum(row["model"]["seconds"] for row in nonempty) / len(nonempty)
summary = {
    "cases": len(cases),
    "accepted": len(accepted),
    "rejected": len(rejected),
    "skipped_empty": len(skipped),
    "acceptance_rate_nonempty": round(len(accepted) / len(nonempty), 3),
    "accepted_covering_every_column": len(all_columns),
    "accepted_with_all_columns": all_columns,
    "accepted_complete": len(accepted_complete),
    "accepted_complete_with_false_incompleteness_wording": len(false_complete_cases),
    "false_incompleteness_cases": false_complete_cases,
    "average_model_seconds_nonempty": round(avg_seconds, 2),
    "rejected_cases": [row["case"] for row in rejected],
    "pairwise_result": MANUAL[run_slug]["pairwise"],
}
print(json.dumps(summary, indent=2, ensure_ascii=False))
out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
