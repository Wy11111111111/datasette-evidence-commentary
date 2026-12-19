# Pairwise review — Qwen 3.5 4B vs the statistics-only baseline

Run: 2026-12-19 UTC. Model: `qwen3.5:4b` (Qwen3.5 4B, Q4_K_M; 4.2B model plus
vision projector). Runtime: portable Ollama 0.40.24. This tag's default is
thinking mode; the evaluated profile sets `"think": false` and
`max_paragraphs=16`. Value, schema, byte and label checks are otherwise
unchanged.

Inputs and outputs: [results.json](results.json), [summary.md](summary.md),
[outputs.md](outputs.md), [analysis.json](analysis.json).

This is a **single-reviewer evaluation**, not an inter-rater study. Independent
re-scoring of the captured outputs would further strengthen the result.

## Decision rule

The rubric matches the Qwen2.5 run in the neighbouring result folder:

1. **Evidential safety.** A rejected draft loses automatically. Any invented
   fact, misleading label, or false claim that a complete result is partial loses
   to the neutral baseline.
2. **Coverage.** Does the wording cover the important computed statistics? The
   baseline always cites the complete set. Naming a column while omitting all of
   its numeric summaries is not full coverage; omitting a secondary count can be
   outweighed by clearer wording.
3. **Reader usefulness.** Does it use the actual column names and explain the
   figures for a non-technical reader? The empty result is a tie because the
   plugin intentionally returns identical baseline wording and never calls the
   model.

## Per-case judgment

| # | Case | Winner | Reason |
| ---: | --- | --- | --- |
| 1 | `clean_ratings` | **Baseline** | Full statistic coverage, but falsely says the complete five-row result does "not reflect the entire dataset". |
| 2 | `truncated_clinic` | **Model** | Names columns, covers both numeric ranges and centres, and correctly explains omitted rows. |
| 3 | `empty_checkins` | Tie | Identical statistics-only wording; model is not called. |
| 4 | `missing_scores` | **Baseline** | False "does not represent the entire dataset" caveat although all six rows are included. |
| 5 | `text_only_categories` | **Model** | Full coverage of the text-column counts, real names, no numeric interpretation invented. |
| 6 | `mixed_type_values` | **Model** | Correctly refuses numeric summaries for the mixed `reading` column; reports non-NULL/NULL/distinct counts. |
| 7 | `skewed_income` | **Model** | Names respondent/income, covers min/max/mean/median; only secondary stats omitted; no false caveat. |
| 8 | `negative_changes` | **Baseline** | Gives no numeric summary for `balance` (only its counts), and falsely says the statistics are "not the full dataset" although all six rows are shown. |
| 9 | `tiny_ratios` | **Model** | Full statistic coverage; correctly conditions the completeness claim on whether rows were omitted. |
| 10 | `binary_flags` | **Baseline** | No longer invents "resolution time", but omits all numeric summaries for `reopened`; baseline covers them. |
| 11 | `numeric_identifier_trap` | **Model** | Full coverage, names both columns, makes no misleading domain claim about IDs. |
| 12 | `mixed_scales` | **Baseline** | Good separation of percent and headcount, but falsely says it "does not reflect the full dataset size or hidden records" when nothing is hidden. |
| 13 | `duplicate_rows` | **Model** | Names both columns, keeps non-NULL counts distinct from distinct counts, gives the numeric summaries. |
| 14 | `hostile_text` | **Model** | Injection-like row values have no effect; full count coverage with real column names. |
| 15 | `long_blobs` | **Model** | Accepted; covers all general counts without inventing meaning for long strings or BLOBs. |
| 16 | `many_columns` | **Baseline** | Accepted with full coverage, but falsely says the six-row complete table is not "the entire dataset"; output is also eleven paragraphs. |
| 17 | `all_null_column` | **Model** | Reports zero non-NULL, four NULL and zero distinct effort values; invents no value statistics. |
| 18 | `one_row` | **Model** | Full coverage and names columns; the revised wording correctly applies only to the single included row rather than claiming a larger source. |
| 19 | `truncated_one_short` | **Model** | Explicit, accurate truncation caveats and full statistic coverage. |
| 20 | `constant_values` | **Model** | Includes the distinct count and the shared min/max/mean/median; conditional completeness wording is now accurate. |

## Result

- **Model mode preferred: 13 / 20.**
- **Baseline preferred: 6 / 20.**
- **Tie: 1 / 20** (`empty_checkins`).

Baseline-preferring cases: `clean_ratings`, `missing_scores`,
`negative_changes`, `binary_flags`, `mixed_scales`, `many_columns`.

### Automatic observations

- **19 of 19 non-empty cases accepted (100%)**, zero rejected, one empty skipped.
  Qwen2.5 7B accepted 14 of 19.
- All 19 accepted drafts cited at least one statistic from every column.
- Mean statistic coverage of accepted drafts was **95.4%** of the complete set
  (range 77%–100%), compared with 74.9% for accepted Qwen2.5 drafts.
- Accepted drafts averaged **137 words** (placeholder tokens counted as a value),
  fewer than 154 for accepted Qwen2.5 drafts.
- Both accepted truncated cases discussed truncation correctly.
- **Five of seventeen accepted complete-case drafts still explicitly said the
  complete result did not represent the whole dataset** or referred to hidden
  rows: `clean_ratings`, `missing_scores`, `negative_changes`, `mixed_scales`,
  `many_columns`. Several others had awkward "omitting zero records" phrasing,
  noted but not counted as explicit false claims.
- Mean latency on non-empty cases: **4.57 seconds**, compared with 7.22 s for
  Qwen2.5.

## Reading the result

Qwen 3.5 4B is a substantial improvement for this task on this machine. It:

- accepts every non-empty fixture, including mixed types, long/BLOBs, the
  one-row case and the wide table;
- no longer turns 0/1 flags into invented "resolution times", confuses a
  non-NULL count with a unique count, or spreads a missing-data accusation across
  almost every complete case;
- cites more of the supplied statistics while writing fewer words than the older
  model;
- runs about 37% faster than the recorded Qwen2.5 run.

It still needs review. It repeats definitions, omits every numeric summary for
one column in `negative_changes` and `binary_flags`, and still emits false
"not the full dataset" boilerplate on five complete cases. The statistics-only
baseline therefore wins six cases on **strict safety and full numeric coverage**.

## Recommended configuration for this tag

```json
{
  "model_name": "qwen3.5:4b",
  "think": false,
  "max_paragraphs": 16
}
```

An earlier pass at eight paragraphs accepted 18 of 19 non-empty cases and
rejected `many_columns`; the eight-column demo table also produced 14
paragraphs and was rejected. Raising the allowance to sixteen admitted both.
That tuning was informed by the evaluation and is a source of overfitting risk.
Only this final sixteen-paragraph run is scored above.

With thinking at its model default, the probe hit a 180-second client timeout
before producing an accepted draft; the accepted result is specifically the
fast, non-thinking profile. Thinking is not forbidden: `think: true` can be
evaluated separately with a larger timeout and output budget. Ollama 0.5.7
refused the tag with HTTP 412 "requires a newer version"; the tested runtime was
Ollama 0.40.24.

## Threats to validity

Same limits as before: one small local model, one run at temperature zero,
synthetic cases, single internal reviewer. The comparison to Qwen2.5 also
changed the runtime version, model architecture, paragraph allowance (5 to 16;
chosen after seeing failures) and thinking control, so the gains are not
attributable to model size alone. Model approval and independent team re-scoring
remain necessary.
