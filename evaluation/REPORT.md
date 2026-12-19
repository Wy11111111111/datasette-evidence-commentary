# Evaluation report — twenty cases against a statistics-only baseline

The research artefacts are the fixtures in [cases.py](cases.py), the reproducible
runner in [run_evaluation.py](run_evaluation.py), and two captured runs with
their own single-reviewer pairwise notes:

- [Qwen2.5 7B / Ollama 0.5.7](results/qwen2.5-7b/review.md)
- [Qwen3.5 4B / Ollama 0.40.24](results/qwen3.5-4b/review.md)

## Question

Does asking a local Ollama model for editable plain-language wording add
useful, trustworthy interpretation beyond presenting the same computed
statistics without a model?

## Headline comparison

| Measure | Qwen2.5 7B | Qwen3.5 4B |
| --- | ---: | ---: |
| Non-empty cases sent | 19 | 19 |
| Accepted by strict validation | 14 (73.7%) | **19 (100%)** |
| Rejected | 5 | **0** |
| Empty cases skipped by design | 1 | 1 |
| Accepted drafts covering every column | 14 / 14 | 18 / 18 |
| Mean statistic coverage of accepted drafts | 74.9% | **95.4%** |
| Wrong/misleading domain interpretation found in review | 3 cases | 0 cases |
| Accepted complete drafts with explicit false partial-data claim | 11 / 13 | **5 / 17** |
| Mean latency on non-empty cases | 7.22 s | **4.57 s** |
| Pairwise: baseline / model / tie | 18 / 1 / 1 | **6 / 13 / 1** |

Qwen 3.5 4B is clearly better on this suite, but the baseline still wins six
cases through fuller statistic coverage or safer wording. Both runs used the
same prompt design, validator, twenty fixtures and human-approval UI. The
Qwen3.5 run explicitly disabled thinking and allowed sixteen paragraphs (the
Qwen2.5 run used the default five), so improvements are not attributable to
model size alone. See the [Qwen3.5 review](results/qwen3.5-4b/review.md).

## Run 1 — Qwen2.5 7B on Ollama 0.5.7

### Setup

- **System:** Datasette evidence-commentary plugin, commit under test recorded
  in the Git history.
- **Baseline:** deterministic template assembled by the plugin from the same
  snapshot. No network or model call.
- **Model mode:** `qwen2.5:7b` via Ollama 0.5.7 at the loopback `/api/chat`
  endpoint. Temperature zero. Bounded request and response.
- **What the model receives:** language, truncation boolean, safe column names,
  and each statistic's label, definition and a placeholder handle. It does **not**
  receive raw rows or raw numeric values. This is deliberate: it prevents the
  model from copying or rounding a computed number. The application substitutes
  the computed display value only after validation and human approval.
- **What is compared:** the placeholder draft that the reader sees in the
  editable page. Both modes get the same non-removable automatic completeness
  notice in the actual product, so that notice is excluded from the comparison.
- **Cases:** twenty synthetic snapshots covering clean numeric tables, empty and
  truncated results, NULLs, mixed types, outliers, negative values, tiny rates,
  binary flags, numeric identifiers, mixed scales, duplicates, hostile text,
  long/BLOB values, a wide table, an all-NULL column, a one-row result and a
  constant column.

### Results

**The statistics-only baseline was preferred in 18 of 20 cases; the model mode
won 1; 1 was a tie where both intentionally return the same empty-result
wording.**

On the automated part of the protocol:

| Measure | Result |
| --- | ---: |
| Non-empty cases sent to the model | 19 |
| Drafts accepted by strict validation | 14 (73.7%) |
| Drafts rejected by strict validation | 5 |
| Empty cases deliberately not sent | 1 |
| Accepted drafts citing a statistic from every column | 14 / 14 |
| Accepted complete-case drafts that wrongly suggested missing rows | 11 / 13 |
| Accepted truncated-case drafts that mentioned truncation | 1 / 1 |
| Mean response time on non-empty cases (local GPU) | about 7.2 s |

The five rejected cases were `mixed_type_values`, `long_blobs`, `many_columns`,
`one_row` and `truncated_one_short`. The gate rejected, rather than repaired:

- raw labels such as `(c01)` that include digits outside a placeholder
  (`mixed_type_values`, `one_row`, `truncated_one_short`);
- an overlong paragraph list (`long_blobs`);
- invented figures in a narrative (`many_columns`).

[Read the full pairwise review](results/qwen2.5-7b/review.md) for case-level
reasons.

### Where the baseline wins

The baseline was better whenever the model's extra prose was not supported by
the supplied evidence, even when the substituted figures were correct:

1. **False incompleteness warnings.** On eleven accepted complete results the
   draft said the dataset was a "larger dataset", "only a portion", "incomplete",
   or that more rows might exist. That contradicts the completeness metadata and
   could mislead a reader.
2. **Wrong domain interpretation.** `binary_flags` turned the mean of 0/1
   resolution flags into an "average resolution time". `numeric_identifier_trap`
   treated the mean of order IDs as an "average order ID". `duplicate_rows`
   described the non-NULL count as "unique responses".
3. **Baseless speculation about missing values.** `tiny_ratios` and
   `missing_scores` discussed missing data when the relevant NULL count was zero.
4. **Rejected output.** Five drafts broke the output contract. The gate was
   right to refuse them; the baseline remains valid by construction.

These are exactly the failure modes the project brief calls trust problems. A
model that restates computed figures can still reduce trust through the claims
it attaches to them.

### Where the model mode helps

`truncated_clinic` was the model's one clear win. It covered every column, used
only validated placeholders, explained that the preview was a subset, and was
easier for a non-technical reader than the mechanical baseline. Every accepted
draft also achieved full column coverage. The editable review step is what makes
that useful draft safe: the model never publishes or approves its own wording.

## Run 2 — Qwen3.5 4B on Ollama 0.40.24

Setup: tag `qwen3.5:4b` (reported as 4.2B parameters plus a vision projector,
Q4_K_M). The local Ollama 0.5.7 rejected this tag with HTTP 412 requiring a
newer runtime. A portable Ollama 0.40.24 was used on loopback. The model's
default for this tag is thinking; setting `"think": false` made generation fast
and bounded. `max_paragraphs=16` was used after an eight-paragraph pass rejected
the wide fixture and the eight-column demo; an early probe returned six
paragraphs. Only the final sixteen-paragraph run is reported here.

Command:

```powershell
.\.venv\Scripts\python.exe -m evaluation.run_evaluation `
  --model qwen3.5:4b --think false --max-paragraphs 16 --timeout 120
```

### Results

**The baseline was preferred in 6 of 20 cases, Qwen3.5 4B in 13, with 1 tie**
(the empty case returns identical baseline wording).

- 19 of 19 non-empty drafts accepted (100%), zero rejected and one empty skipped.
- All 19 accepted drafts cited a statistic from every column; mean statistic
  coverage was 95.4% (range 77%–100%).
- Both accepted truncated results discussed truncation.
- Explicit false partial-data claims were five of seventeen accepted complete
  cases. Several other drafts still used awkward "omitting zero records" or
  "subset" phrasing.
- Accepted drafts averaged 137 words versus 154 for Qwen2.5; both remain more
  repetitive than ideal.
- The model stopped inventing a "resolution time" from the 0/1 ticket flags and
  stopped calling a non-NULL count "unique". It correctly accepted the mixed
  type, long/BLOB, hostile-text and one-row cases rejected in the earlier run.

### Where the baseline still wins

- **Incomplete numeric coverage:** `negative_changes` omitted the numeric
  summaries for `balance`; `binary_flags` omitted all value statistics for
  `reopened`.
- **False completeness caveat:** `clean_ratings`, `missing_scores`,
  `negative_changes`, `mixed_scales` and `many_columns` described an
  all-rows-included preview as not reflecting the whole dataset or as having
  hidden rows.

## What the team should do next

- Re-score both captured `outputs.md` files independently (two reviewers; report
  disagreements).
- Fix the prompt's completeness condition: explicitly require "complete" only
  when `truncated` is false, and never say "larger dataset" for a complete
  result. Both runs show this is still the main weakness.
- Add a model-visible derived signal for binary/identifier columns before asking
  for interpretation (for example, tell the model not to infer units or meaning
  from a column name alone).
- Prefer `qwen3.5:4b` with `think=false` and `max_paragraphs=16` for further
  experiments; confirm with the supervisor that the runtime and model are
  approved before using institutional or real data. Both tested models were
  local installs, not a university-hosted endpoint.
- Keep the baseline visible as a fallback in the UI. On this evidence it is the
  safer default for automatic use, and remains better on several complete cases.

## Honest limitations

These are single-reviewer internal evaluations of two small local models, one
run each at temperature zero. The cases are synthetic stress tests, not a random
sample of real tables. The models deliberately see placeholder handles rather
than numeric magnitudes, so they cannot reason about the size of a mean, the gap
between mean and median, or an outlier's magnitude; that limits how much genuine
interpretation they can add. The Qwen2.5 and Qwen3.5 runs differ in runtime,
paragraph allowance and thinking control as well as model. The Qwen3.5 paragraph
allowance was raised after the eight-paragraph pass, so tuning carries some
overfitting risk. Independent re-scoring would strengthen these manual
judgments.
