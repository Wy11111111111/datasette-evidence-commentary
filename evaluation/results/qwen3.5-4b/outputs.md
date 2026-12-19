# Twenty-case evaluation — captured outputs

Text below is the placeholder template, before UI substitution. The reader UI replaces each placeholder with the application-computed display value and appends the automatic completeness notice shown in the results JSON.

## 1. clean_ratings — Small ratings table

*Focus:* Ordinary numeric summary with two meaningful numeric columns.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows from {{rows.total}} total

This snapshot displays {{rows.shown}} rows out of {{rows.total}} available in the source, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'workshop' has {{c01.non_null}} non-NULL entries and {{c01.null}} NULLs among the preview. It includes {{c01.distinct}} unique values.

Column 'rating' shows {{c02.non_null}} non-NULL entries with {{c02.null}} NULLs, containing {{c02.distinct}} distinct values. Its numeric range spans from {{c02.min}} to {{c02.max}}, averaging {{c02.mean}} and mediating at {{c02.median}}.

Column 'hours' contains {{c03.non_null}} non-NULL entries and {{c03.null}} NULLs, featuring {{c03.distinct}} unique values. The numeric data ranges from {{c03.min}} to {{c03.max}}, with a mean of {{c03.mean}} and median of {{c03.median}}.

These statistics apply strictly to the {{rows.shown}} rows currently visible; they do not reflect the entire dataset.

The definitions for distinct counts compare values by exact bytes for BLOBs or Python equality otherwise, while numeric measures ignore NULL entries.

## 2. truncated_clinic — Clinic waits, truncated

*Focus:* Truncation: displayed rows are a subset of a larger source.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric. Because {{rows.omitted}} rows are outside the preview, every column statistic describes only the displayed rows.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview statistics for patient wait times and satisfaction

This preview displays {{rows.shown}} rows from a total of {{rows.total}}, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

For the 'patient' column, {{c01.non_null}} entries are present while {{c01.null}} are missing. There are {{c01.distinct}} unique patient identifiers among the displayed rows.

The 'wait_minutes' column shows {{c02.non_null}} non-null values, with {{c02.null}} nulls. Among these, the shortest wait is {{c02.min}}, the longest is {{c02.max}}, and the average duration is {{c02.mean}}. The median wait time is {{c02.median}}.

Regarding 'satisfaction', {{c03.non_null}} rows contain data versus {{c03.null}} nulls. The distinct satisfaction values count is {{c03.distinct}}. The minimum value is {{c03.min}}, the maximum is {{c03.max}}, and the mean is {{c03.mean}}.

The median satisfaction score is {{c03.median}}. All statistics above apply only to the {{rows.shown}} rows included in this preview.

Since {{rows.omitted}} rows are excluded, these figures do not represent the full dataset's distribution or totals.

- Caveat: This preview covers only {{rows.shown}} of {{rows.total}} rows, so column statistics reflect incomplete data.
- Caveat: The omitted {{rows.omitted}} rows may contain significantly different values that alter overall trends.

## 3. empty_checkins — Empty check-in table

*Focus:* Empty result: row and column counts only; no model call is made.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

This result has {{rows.shown}} displayed rows. The preview contains {{columns.count}} columns, of which {{columns.numeric}} qualify as numeric. No column value statistics can be interpreted from an empty result.

### Model mode

*Model skipped for an empty result; baseline wording returned.*

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

This result has {{rows.shown}} displayed rows. The preview contains {{columns.count}} columns, of which {{columns.numeric}} qualify as numeric. No column value statistics can be interpreted from an empty result.

## 4. missing_scores — Scores with missing values

*Focus:* NULL handling in numeric means, medians and counts.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with student and score data

This snapshot displays {{rows.shown}} rows out of a total of {{rows.total}}, omitting {{rows.omitted}} records from the full source. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields suitable for averaging.

In the 'student' column, {{c01.non_null}} entries have values while {{c01.null}} are missing. Among those present, there are {{c01.distinct}} unique student identifiers based on exact byte comparison.

The 'score' column has {{c02.non_null}} valid numeric entries and {{c02.null}} nulls. Its range spans from a minimum of {{c02.min}} to a maximum of {{c02.max}}.

Statistical measures for scores include an average of {{c02.mean}}, a median of {{c02.median}}, and {{c02.distinct}} unique values calculated using Python equality rules.

These figures describe only the displayed preview; they do not represent the entire dataset or imply relationships beyond what is explicitly computed.

## 5. text_only_categories — Text-only team feedback

*Focus:* No numeric column exists; distinct and NULL counts only.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

The third column is not classified as numeric. It has {{c03.non_null}} non-NULL values, {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows from {{rows.total}} total

This snapshot displays {{rows.shown}} rows out of {{rows.total}} available in the source, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'team' has {{c01.non_null}} non-NULL entries and {{c01.null}} NULLs, with {{c01.distinct}} unique values among the displayed rows.

Column 'city' shows {{c02.non_null}} non-NULL entries and {{c02.null}} NULLs, containing {{c02.distinct}} distinct values in this preview.

Column 'comment' includes {{c03.non_null}} non-NULL entries and {{c03.null}} NULLs, with {{c03.distinct}} unique values found among the shown rows.

All counts above apply strictly to the {{rows.shown}} rows included in this specific example.

## 6. mixed_type_values — Mixed numbers and numeric-looking text

*Focus:* A mixed-type column must not be treated as numeric.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with {{columns.count}} columns

This snapshot displays {{rows.shown}} rows out of a total of {{rows.total}} available in the source. The preview omits {{rows.omitted}} rows that are not shown here.

The result contains {{columns.count}} columns, including {{c01.non_null}} non-NULL entries for 'item' and {{c02.non_null}} non-NULL entries for 'reading'.

For the 'item' column, there are {{c01.null}} NULL values among the displayed rows, while {{c01.distinct}} unique non-NULL values exist.

Similarly, the 'reading' column has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values within this preview.

All numeric classifications apply only to the {{rows.shown}} rows currently visible in this table view.

## 7. skewed_income — Skewed values with one large outlier

*Focus:* Mean and median differ sharply; classification alone is not interpretation.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview statistics for respondent and income data

This preview displays {{rows.shown}} rows from a total of {{rows.total}} available records. The dataset contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

For the respondent column, {{c01.non_null}} entries have values while {{c01.null}} are missing. There are {{c01.distinct}} unique non-NULL respondent identifiers shown.

The income column shows {{c02.non_null}} valid numeric entries against {{c02.null}} nulls. Among these, the minimum value is {{c02.min}} and the maximum is {{c02.max}}.

The arithmetic mean of displayed income values is {{c02.mean}}, with a median of {{c02.median}}. These figures apply only to the rows currently visible in this preview.

All numeric calculations exclude NULL entries and are based solely on the {{rows.shown}} records presented here.

## 8. negative_changes — Changes can be negative

*Focus:* Signed numeric values and an all-negative column.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview statistics for {{columns.count}} columns across {{rows.shown}} rows

This snapshot displays {{rows.shown}} rows from a total of {{rows.total}}, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'region' shows {{c01.non_null}} non-NULL entries and {{c01.null}} NULLs, with {{c01.distinct}} unique values among the displayed rows.

Column 'change' has {{c02.non_null}} non-NULL values and {{c02.null}} NULLs. Its range spans from {{c02.min}} to {{c02.max}}, with an average of {{c02.mean}} and a median of {{c02.median}}.

Column 'balance' contains {{c03.non_null}} non-NULL entries and {{c03.null}} NULLs, featuring {{c03.distinct}} distinct values.

The numeric statistics for 'change' and 'balance' are calculated only on the displayed rows, not the full dataset.

## 9. tiny_ratios — Very small rates

*Focus:* Display rounding must not turn small values into zero.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with site and conversion rate data

This snapshot displays {{rows.shown}} rows from a total of {{rows.total}}, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'site' appears in {{c01.non_null}} non-NULL entries and {{c01.null}} NULL entries among the preview. There are {{c01.distinct}} unique site values shown.

Column 'conversion_rate' is present in {{c02.non_null}} non-NULL rows and {{c02.null}} NULL rows, with {{c02.distinct}} distinct values visible.

Numeric statistics for conversion rate include a minimum of {{c02.min}}, a maximum of {{c02.max}}, an average of {{c02.mean}}, and a median of {{c02.median}}.

These figures describe only the displayed subset; they do not reflect the entire source table unless no rows were omitted.

The definitions rely on exact byte comparison for BLOBs and Python equality for other types when counting distinct values.

## 10. binary_flags — Yes/no flags stored as zero and one

*Focus:* Binary values have numeric means that are proportions.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows across three ticket columns

This snapshot displays {{rows.shown}} rows from a total of {{rows.total}}, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'ticket' has {{c01.non_null}} non-NULL entries and {{c01.null}} NULLs, with {{c01.distinct}} unique values among the preview.

Column 'resolved' shows {{c02.non_null}} non-NULL values and {{c02.null}} NULLs. Its numeric range spans from {{c02.min}} to {{c02.max}}, averaging {{c02.mean}} with a median of {{c02.median}}.

Column 'reopened' contains {{c03.non_null}} non-NULL entries and {{c03.null}} NULLs, featuring {{c03.distinct}} distinct values.

The statistics above describe only the {{rows.shown}} rows included in this specific preview.

## 11. numeric_identifier_trap — Numeric IDs beside amounts

*Focus:* A numeric identifier is classified as numeric; averaging IDs is not useful.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is numeric. Among its {{c01.non_null}} non-NULL values, the minimum is {{c01.min}}, the maximum is {{c01.max}}, the mean is {{c01.mean}} and the median is {{c01.median}}. It has {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values in the displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview statistics for order_id and amount columns

This preview displays {{rows.shown}} rows from a total of {{rows.total}} available rows, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

For the order_id column, {{c01.non_null}} values are present while {{c01.null}} entries are missing. Among non-null entries, there are {{c01.distinct}} unique identifiers ranging from a minimum of {{c01.min}} to a maximum of {{c01.max}}. The average value is {{c01.mean}} and the median is {{c01.median}}.

The amount column shows {{c02.non_null}} non-null values against {{c02.null}} nulls. Unique amounts found are {{c02.distinct}}, with a minimum of {{c02.min}} and maximum of {{c02.max}}. The arithmetic mean is {{c02.mean}} and the median value is {{c02.median}}.

All statistics above apply strictly to the {{rows.shown}} rows included in this specific preview snapshot.

The definitions confirm that numeric calculations exclude null values and compare non-null entries exactly as stored.

## 12. mixed_scales — Percentages and headcounts

*Focus:* Similar numeric columns live on very different scales.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with stats for team, percent, and headcount

This preview displays {{rows.shown}} rows out of a total of {{rows.total}}, omitting {{rows.omitted}} records from the source. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

For the 'team' column, {{c01.non_null}} entries are present while {{c01.null}} are missing. There are {{c01.distinct}} unique team names among the displayed rows.

The 'percent' column has {{c02.non_null}} non-NULL values and {{c02.null}} NULLs. Among valid numbers, the range spans from {{c02.min}} to {{c02.max}}, with an average of {{c02.mean}} and a median of {{c02.median}}.

In the 'headcount' column, {{c03.non_null}} rows contain data versus {{c03.null}} missing values. The distinct headcount figures range from {{c03.min}} to {{c03.max}}, averaging {{c03.mean}} with a median of {{c03.median}}.

These statistics describe only the {{rows.shown}} rows currently visible; they do not reflect the full dataset size or hidden records.

Column values are compared using exact byte matching for BLOBs and standard equality otherwise when determining distinct counts.

Numeric calculations exclude any NULL entries found in the displayed preview.

The mean, median, min, and max figures apply strictly to non-NULL numeric values within this specific row subset.

## 13. duplicate_rows — Repeated responses

*Focus:* Distinct counts are smaller than non-NULL counts.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with stats for response and score

This preview displays {{rows.shown}} rows out of a total of {{rows.total}}, omitting {{rows.omitted}} records from the source. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

For the response column, {{c01.non_null}} values are present while {{c01.null}} entries are missing. There are {{c01.distinct}} unique non-NULL responses shown in this sample.

The score column has {{c02.non_null}} valid numbers and {{c02.null}} nulls. Among these, the smallest value is {{c02.min}}, the largest is {{c02.max}}, and the average is {{c02.mean}}.

Additionally, the median score for this preview is {{c02.median}}, representing the middle value of the sorted non-NULL scores.

These statistics apply strictly to the {{rows.shown}} rows included in this specific snapshot.

## 14. hostile_text — Hostile-looking text values

*Focus:* Prompt-injection text, HTML-like text and a spreadsheet formula are row data.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows across {{columns.count}} columns

This snapshot displays {{rows.shown}} rows from a total of {{rows.total}} available in the source. The preview omits {{rows.omitted}} rows that are not shown here.

The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields. Column 'label' has {{c01.non_null}} non-NULL values and {{c01.null}} NULL values among the displayed rows.

Column 'note' shows {{c02.non_null}} non-NULL entries and {{c02.null}} NULL entries in this view. There are {{c01.distinct}} unique non-NULL values for 'label' and {{c02.distinct}} unique non-NULL values for 'note'.

These statistics apply strictly to the {{rows.shown}} rows included in this specific preview window.

The definitions confirm that numeric columns contain finite numbers, while distinct counts compare exact stored values. All counts are derived solely from the displayed data.

## 15. long_blobs — Long strings and binary payloads

*Focus:* Preview truncation and BLOB summarisation without leaking cell text to the prompt.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

The third column is not classified as numeric. It has {{c03.non_null}} non-NULL values, {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows across {{columns.count}} columns

This snapshot displays {{rows.shown}} rows from a total of {{rows.total}}, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'item' has {{c01.non_null}} non-NULL entries and {{c01.null}} NULLs, with {{c01.distinct}} unique values among the displayed rows.

Column 'note' shows {{c02.non_null}} non-NULL entries and {{c02.null}} NULLs, containing {{c02.distinct}} distinct values in this preview.

Column 'payload' contains {{c03.non_null}} non-NULL entries and {{c03.null}} NULLs, with {{c03.distinct}} unique values visible here.

All counts refer strictly to the {{rows.shown}} rows included in this specific example view.

## 16. many_columns — Wide table with many small columns

*Focus:* A wider schema and many statistics within the bounded prompt budget.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is numeric. Among its {{c01.non_null}} non-NULL values, the minimum is {{c01.min}}, the maximum is {{c01.max}}, the mean is {{c01.mean}} and the median is {{c01.median}}. It has {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values in the displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

The fourth column is numeric. Among its {{c04.non_null}} non-NULL values, the minimum is {{c04.min}}, the maximum is {{c04.max}}, the mean is {{c04.mean}} and the median is {{c04.median}}. It has {{c04.null}} NULL values and {{c04.distinct}} distinct non-NULL values in the displayed rows.

The fifth column is numeric. Among its {{c05.non_null}} non-NULL values, the minimum is {{c05.min}}, the maximum is {{c05.max}}, the mean is {{c05.mean}} and the median is {{c05.median}}. It has {{c05.null}} NULL values and {{c05.distinct}} distinct non-NULL values in the displayed rows.

The sixth column is numeric. Among its {{c06.non_null}} non-NULL values, the minimum is {{c06.min}}, the maximum is {{c06.max}}, the mean is {{c06.mean}} and the median is {{c06.median}}. It has {{c06.null}} NULL values and {{c06.distinct}} distinct non-NULL values in the displayed rows.

The seventh column is not classified as numeric. It has {{c07.non_null}} non-NULL values, {{c07.null}} NULL values and {{c07.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview statistics for {{rows.shown}} rows across {{columns.count}} columns

This snapshot displays {{rows.shown}} rows out of a total of {{rows.total}}, omitting {{rows.omitted}} records from the full source. The result includes {{columns.count}} columns, with {{columns.numeric}} classified as numeric types.

For the 'id' column, {{c01.non_null}} values are present while {{c01.null}} are missing. Among non-null entries, there are {{c01.distinct}} unique identifiers ranging from a minimum of {{c01.min}} to a maximum of {{c01.max}}, with an average of {{c01.mean}} and median of {{c01.median}}.

The 'score' column shows {{c02.non_null}} non-null entries versus {{c02.null}} nulls. Its distinct count is {{c02.distinct}}, spanning from {{c02.min}} to {{c02.max}}. The arithmetic mean is {{c02.mean}} and the median value is {{c02.median}}.

In the 'hours' column, {{c03.non_null}} records contain data while {{c03.null}} do not. There are {{c03.distinct}} unique hours recorded between {{c03.min}} and {{c03.max}}, averaging {{c03.mean}} with a median of {{c03.median}}.

The 'attendance' column has {{c04.non_null}} non-null values and {{c04.null}} nulls. It contains {{c04.distinct}} unique attendance figures from {{c04.min}} to {{c04.max}}, with a mean of {{c04.mean}} and median of {{c04.median}}.

For the 'rating' column, {{c05.non_null}} entries exist against {{c05.null}} missing ones. The set includes {{c05.distinct}} unique ratings between {{c05.min}} and {{c05.max}}, averaging {{c05.mean}} with a median of {{c05.median}}.

The 'delay' column records {{c06.non_null}} non-null values and {{c06.null}} nulls. Unique delays range from {{c06.min}} to {{c06.max}}, totaling {{c06.distinct}} distinct values, with a mean of {{c06.mean}} and median of {{c06.median}}.

Finally, the 'group' column has {{c07.non_null}} non-null entries and {{c07.null}} nulls. It contains {{c07.distinct}} unique groups among the displayed rows.

All numeric statistics (mean, median, min, max) are calculated strictly from the {{rows.shown}} rows included in this preview and do not reflect the entire dataset of {{rows.total}}.

The definitions for non-null counts, distinct values, and measures apply only to the finite numbers found within these specific displayed rows.

No causal relationships or external data sources are implied by these computed figures.

## 17. all_null_column — A column that is entirely NULL

*Focus:* All-NULL column is not numeric; no value statistics may be invented.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

The third column is not classified as numeric. It has {{c03.non_null}} non-NULL values, {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with task, effort, and owner data

This snapshot displays {{rows.shown}} rows from a total of {{rows.total}}, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'task' has {{c01.non_null}} non-NULL entries and {{c01.null}} NULLs, with {{c01.distinct}} unique values among the displayed rows.

Column 'effort' shows {{c02.non_null}} non-NULL entries and {{c02.null}} NULLs, containing {{c02.distinct}} distinct values in this preview.

Column 'owner' contains {{c03.non_null}} non-NULL entries and {{c03.null}} NULLs, with {{c03.distinct}} unique values visible here.

All counts refer strictly to the {{rows.shown}} rows included in this specific example view.

## 18. one_row — A single displayed row

*Focus:* Every value statistic equals the one observed value; one row cannot show variation.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with key performance indicators and values

This snapshot displays {{rows.shown}} rows from a total of {{rows.total}}, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'kpi' has {{c01.non_null}} non-NULL entries and {{c01.null}} NULLs among the preview. It includes {{c01.distinct}} unique values based on exact byte comparison for BLOBs or Python equality otherwise.

Column 'value' shows {{c02.non_null}} non-NULL entries and {{c02.null}} NULLs in this view. The distinct count for 'value' is {{c02.distinct}}.

Numeric analysis of 'value' indicates a minimum of {{c02.min}}, a maximum of {{c02.max}}, an arithmetic mean of {{c02.mean}}, and a median of {{c02.median}} among non-NULL displayed rows.

These statistics describe only the {{rows.shown}} rows included in this specific preview snapshot.

## 19. truncated_one_short — Almost complete but one row omitted

*Focus:* Even one omitted row triggers the incomplete notice and limits column statistics.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric. Because {{rows.omitted}} rows are outside the preview, every column statistic describes only the displayed rows.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with city and score data

This preview displays {{rows.shown}} rows from a total of {{rows.total}}, omitting {{rows.omitted}} records. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

The 'city' column has {{c01.non_null}} non-NULL entries and {{c01.null}} NULLs, with {{c01.distinct}} unique values among the displayed rows.

The 'score' column shows {{c02.non_null}} non-NULL values and {{c02.null}} NULLs, containing {{c02.distinct}} distinct numbers.

Numeric analysis for 'score' indicates a minimum of {{c02.min}}, a maximum of {{c02.max}}, an average of {{c02.mean}}, and a median of {{c02.median}}.

These statistics apply strictly to the {{rows.shown}} rows shown here, not the full dataset.

- Caveat: Because this preview is truncated, it covers only {{rows.shown}} of {{rows.total}} rows. Column statistics reflect data from these specific rows only.
- Caveat: The omitted {{rows.omitted}} rows are excluded from all counts and calculated values presented in this commentary.

## 20. constant_values — A constant numeric column

*Focus:* No variation: min, max, median and mean coincide and distinct is one.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen3.5:4b`.*

### Preview shows {{rows.shown}} rows with group and score data

This snapshot displays {{rows.shown}} rows out of a total of {{rows.total}}, omitting {{rows.omitted}} records from the source. The result contains {{columns.count}} columns, including {{columns.numeric}} numeric fields.

Column 'group' appears in {{c01.non_null}} non-NULL entries and has {{c01.null}} NULL values among the preview. It includes {{c01.distinct}} unique non-NULL values based on exact byte comparison.

Column 'score' is present in {{c02.non_null}} non-NULL rows and contains {{c02.null}} NULLs. The distinct count for this column is {{c02.distinct}}.

Numeric analysis of 'score' reveals a minimum value of {{c02.min}}, a maximum of {{c02.max}}, and an arithmetic mean of {{c02.mean}}. The median value is {{c02.median}}.

These statistics apply strictly to the {{rows.shown}} rows shown here. They do not reflect the full dataset unless all rows are included in this preview.

