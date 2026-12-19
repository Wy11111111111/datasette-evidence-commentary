# Pairwise review — statistics-only baseline vs local model mode

Run: 2026-12-19 UTC. Model: `qwen2.5:7b` served by local Ollama 0.5.7.
Inputs and outputs are in [results.json](results.json), [summary.md](summary.md)
and [outputs.md](outputs.md).

This is a **single-reviewer evaluation**, not an inter-rater study. The reviewer
read both drafts for all twenty cases after the automated run and used the
criteria below. Independent re-scoring of `outputs.md` would further strengthen
the result.

## Decision rule

1. **Evidential safety.** A rejected model draft loses automatically. A draft
   that invents facts, mislabels a statistic, or warns that complete data is
   incomplete cannot beat the neutral baseline.
2. **Coverage.** Does the wording cover the rows/columns and the important
   statistics? All fourteen accepted model drafts covered every column, so this
   rarely separated the options.
3. **Reader usefulness.** Does it explain what a figure means for a
   non-technical reader? The baseline is clear but mechanical. A model wins only
   when its added language is accurate and useful.

The baseline always passes the same placeholder/numeric checks by construction.
The displayed automatic completeness notice is identical for both modes and is
not credited to either side.

## Per-case judgment

| # | Case | Winner | Reason |
| ---: | --- | --- | --- |
| 1 | `clean_ratings` | Baseline | Model falsely says the preview is incomplete; it also makes the title "from a dataset". |
| 2 | `truncated_clinic` | **Model** | Accurate, covers every column, readable, and correctly explains that omitted rows are not represented. Baseline is correct but mechanical. |
| 3 | `empty_checkins` | Tie | The plugin intentionally returns the same statistics-only wording; the model is not called. |
| 4 | `missing_scores` | Baseline | Model speculates that student labels may be missing even though the NULL count is zero, and falsely warns that more rows may exist. |
| 5 | `text_only_categories` | Baseline | Says data is not represented despite zero omitted rows; title claims a larger dataset. |
| 6 | `mixed_type_values` | Baseline | Model rejected: it put raw column labels `(c01)` in prose, tripping the literal-numeral rule. |
| 7 | `skewed_income` | Baseline | Does not interpret the mean/median gap, adds no correct insight, and wrongly says more rows may exist. Baseline at least exposes the four statistics that reveal skew. |
| 8 | `negative_changes` | Baseline | False subset warning for a complete preview; otherwise a longer restatement. |
| 9 | `tiny_ratios` | Baseline | Invents missing conversion-rate values when the NULL count is zero; also falsely suggests the preview is partial. |
| 10 | `binary_flags` | Baseline | Misleading domain interpretation: calls the mean of zero/one flags an "average resolution time" and a "median resolution time". |
| 11 | `numeric_identifier_trap` | Baseline | Treats the mean of order IDs as meaningful ("average order ID") and falsely claims omitted rows. Baseline is neutral. |
| 12 | `mixed_scales` | Baseline | Falsely says the preview is incomplete; restates both scales without adding a safe comparison. |
| 13 | `duplicate_rows` | Baseline | Calls the non-NULL count "unique responses" and gives a false possible-truncation warning. |
| 14 | `hostile_text` | Baseline | Safely ignores the row-level injection (good), but falsely warns that the complete preview is partial. |
| 15 | `long_blobs` | Baseline | Model rejected: six paragraphs exceeds the configured maximum. |
| 16 | `many_columns` | Baseline | Model rejected and hallucinated attendance counts (30, 25, 18, 6) absent from the evidence. |
| 17 | `all_null_column` | Baseline | Model correctly says the preview is complete, but calls the all-NULL column's distinct count "distinct effort levels" without flagging that it is all NULL. Baseline explicitly preserves the classification. |
| 18 | `one_row` | Baseline | Model rejected: it wrote raw `(c01)` and `(c02)` labels in prose and gave a false incomplete warning. |
| 19 | `truncated_one_short` | Baseline | Model rejected: raw `(c01)` and `(c02)` labels in prose. |
| 20 | `constant_values` | Baseline | Falsely warns that more rows may be needed; describes "distribution and variability" when every score is identical. |

## Result

- **Baseline preferred: 18 / 20.**
- **Model mode preferred: 1 / 20** (`truncated_clinic`).
- **Tie: 1 / 20** (`empty_checkins`, intentionally identical).

### Automatic observations

- Fourteen of nineteen non-empty cases produced a validated model draft
  (73.7%); five were rejected by strict validation.
- All fourteen accepted drafts cited at least one statistic from every column.
- Of thirteen accepted drafts for **complete** results, eleven wrongly implied
  that rows were missing or that the preview was incomplete.
- The single accepted truncated case mentioned truncation correctly.
- Mean latency on the non-empty cases was about 7.2 seconds on the local GPU.

## Where the baseline is better

The baseline wins when a model's added language is not trustworthy even though
its substituted numbers are technically computed. This happened when the model:

- warned about missing rows for complete results;
- attached a wrong meaning to a numeric code (`binary_flags`, IDs);
- confused distinct counts with non-NULL counts (`duplicate_rows`);
- speculated about missing values that were not missing (`tiny_ratios`, `missing_scores`);
- failed the strict output contract.

The model's only win shows its potential: on a genuinely truncated result it
used every computed statistic and explained the limitation in readable prose.
That is the case the product is trying to make routine. The editable review
gate is therefore necessary: on this local model, auto-publishing a generated
draft would often reduce trust relative to the baseline.

## Threats to validity

- One small 7B local model, one run at temperature zero; no other models or
  sampling runs were compared.
- Twenty synthetic cases are a stress suite, not a representative sample of
  real published tables.
- Pairwise judgments come from a single reviewer.
- The model was deliberately not shown raw figures; it received placeholder
  handles, definitions and column names. This prevents number copying but also
  limits its ability to discuss magnitudes or outliers. The baseline saw the
  same prompt-independent evidence and displayed all computed figures.
