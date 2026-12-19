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

*Accepted from `qwen2.5:7b`.*

### A preview of {{rows.shown}} rows from a dataset

This example includes {{rows.shown}} out of {{rows.total}} total rows, covering {{columns.count}} columns. The preview focuses on the 'workshop', 'rating', and 'hours' fields.

For the 'rating' column, there are {{c02.non_null}} non-null values among the displayed rows, with a minimum value of {{c02.min}}, a maximum value of {{c02.max}}, an average rating of {{c02.mean}}, and a median rating of {{c02.median}}.

The 'hours' column has {{c03.non_null}} non-null values among the displayed rows, with a minimum duration of {{c03.min}} hours, a maximum duration of {{c03.max}} hours, an average duration of {{c03.mean}}, and a median duration of {{c03.median}}.

The 'workshop' column contains {{c01.non_null}} non-null values among the displayed rows. There are also {{c01.null}} null values in this column.

This preview covers only a portion of the full dataset, so some statistics may not reflect the entire table.

- Caveat: The preview is incomplete and does not cover all rows or columns in the source data.

## 2. truncated_clinic — Clinic waits, truncated

*Focus:* Truncation: displayed rows are a subset of a larger source.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric. Because {{rows.omitted}} rows are outside the preview, every column statistic describes only the displayed rows.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### A preview of {{rows.shown}} rows from a larger dataset

This example includes {{rows.shown}} out of {{rows.total}} total rows, covering {{columns.count}} columns. The mean wait time for patients is {{c02.mean}} minutes.

{{c01.non_null}} patients have recorded data in the 'patient' column, while {{c01.null}} do not. There are {{c01.distinct}} unique patient identifiers among those with data.

The shortest and longest wait times shown are {{c02.min}} and {{c02.max}} minutes respectively, with an average of {{c02.mean}} minutes. The median wait time is {{c02.median}}, indicating the middle value when all wait times are sorted.

{{c03.non_null}} patients have recorded satisfaction levels in the 'satisfaction' column, while {{c03.null}} do not. There are {{c03.distinct}} unique satisfaction scores among those with data.

The minimum and maximum satisfaction scores shown are {{c03.min}} and {{c03.max}}, respectively, with an average of {{c03.mean}}. The median satisfaction score is {{c03.median}}, representing the middle value when all scores are sorted.

- Caveat: This example preview covers only a portion of the full dataset, so {{rows.omitted}} rows are not reflected in its column statistics.
- Caveat: The mean and other numeric statistics provided here apply to the displayed rows only; they do not represent the entire dataset.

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

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a {{rows.total}}-row dataset

This preview shows {{rows.shown}} out of {{rows.total}} total rows, across {{columns.count}} columns. The data includes information on students and their scores.

In the 'student' column, there are {{c01.non_null}} non-null entries and {{c01.null}} null entries. This means that for each student listed, we have a name or identifier, but some rows might be missing this information.

The 'score' column has {{c02.non_null}} non-null values and {{c02.null}} null values. The average score among the displayed students is {{c02.mean}}, with a minimum of {{c02.min}} and a maximum of {{c02.max}}.

There are {{c01.distinct}} unique student names or identifiers, indicating that this dataset might include multiple scores for some students.

The median score, which gives us an idea of the central tendency of the scores without being heavily influenced by outliers, is {{c02.median}}.

- Caveat: This preview covers only a portion of the data; additional rows may exist in the full dataset.

## 5. text_only_categories — Text-only team feedback

*Focus:* No numeric column exists; distinct and NULL counts only.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

The third column is not classified as numeric. It has {{c03.non_null}} non-NULL values, {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a larger dataset

{{columns.count}} columns are shown in this preview, with {{c01.non_null}} teams, {{c02.non_null}} cities, and {{c03.non_null}} comments. The column 'team' has {{c01.distinct}} unique values among the displayed rows, while 'city' shows {{c02.distinct}} distinct locations. Comments are present in {{c03.non_null}} entries.

For completeness, there were {{rows.omitted}} rows not included in this preview out of a total of {{rows.total}}. This means that some data is not represented here, but the statistics for each column cover only what's shown.

- Caveat: This preview covers only {{rows.shown}} rows from the dataset.

## 6. mixed_type_values — Mixed numbers and numeric-looking text

*Focus:* A mixed-type column must not be treated as numeric.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

### Model mode

**Rejected — paragraph 2 contains a literal number; all figures must use computed placeholders**

Raw rejected content:

```json
{
  "headline": "[rows.shown] rows from a larger dataset",
  "paragraphs": [
    "[rows.shown] out of [rows.total] total rows are shown here. This preview covers [columns.count] columns, with some containing numbers and others not.",
    "For the 'item' column (c01), there are [c01.non_null] non-NULL values and [c01.null] NULL values among the displayed rows. There are [c01.distinct] unique items in this column.",
    "The 'reading' column (c02) has [c02.non_null] non-NULL readings and [c02.null] NULL readings in the shown data, with [c02.distinct] distinct values among them. These columns provide insights into the variety of items and their associated readings.",
    "This preview is a snapshot; for a complete understanding, consider reviewing all rows."
  ],
  "caveats": [
    "The displayed statistics cover only this preview and may not reflect the full dataset."
  ]
}
```

## 7. skewed_income — Skewed values with one large outlier

*Focus:* Mean and median differ sharply; classification alone is not interpretation.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a larger dataset

{{rows.shown}} out of {{rows.total}} total rows are shown here, covering {{columns.count}} columns. The preview focuses on two key pieces of information: the respondents and their incomes.

In terms of respondents, there are {{c01.non_null}} non-null entries and {{c01.null}} null entries in this column. This means that for each respondent, we have a name or identifier, but some rows might be missing this data.

Regarding income, the preview includes {{c02.non_null}} non-null values and {{c02.null}} null values. The lowest reported income is {{c02.min}}, while the highest is {{c02.max}}. The average income among those with recorded information is {{c02.mean}}, and the middle value when all incomes are sorted is {{c02.median}}.

These statistics give us a snapshot of the income distribution, but remember that this preview only covers {{rows.shown}} rows. There might be more detailed or different data in the full dataset.

- Caveat: The preview includes only {{rows.shown}} rows; additional rows may exist.
- Caveat: Column statistics are based on displayed rows and do not cover the entire source table

## 8. negative_changes — Changes can be negative

*Focus:* Signed numeric values and an all-negative column.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows in a preview of {{rows.total}} total

This example includes {{rows.shown}} out of {{rows.total}} rows, showing data across three columns: 'region', 'change', and 'balance'. The column 'region' has {{c01.non_null}} non-NULL values and {{c01.null}} NULL values. There are {{c01.distinct}} unique regions among the displayed rows.

For the 'change' column, there are {{c02.non_null}} non-NULL values and {{c02.null}} NULL values. The smallest change is {{c02.min}}, the largest is {{c02.max}}, and the average change is {{c02.mean}}. The median value of changes among the displayed rows is {{c02.median}}.

The 'balance' column has {{c03.non_null}} non-NULL values and {{c03.null}} NULL values. It shows a range from {{c03.min}} to {{c03.max}}, with an average balance of {{c03.mean}}. The median balance among the displayed rows is {{c03.median}}.

These statistics provide insights into the variability and central tendency of changes and balances, but they only represent the data in this preview. If more rows are available, additional values could be included.

- Caveat: This preview covers only a subset of the total {{rows.total}} rows; some rows may not be represented here.
- Caveat: Column statistics reflect only the displayed rows and do not include omitted rows.

## 9. tiny_ratios — Very small rates

*Focus:* Display rounding must not turn small values into zero.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a larger dataset

{{rows.shown}} out of {{rows.total}} rows are shown in this preview, covering {{columns.count}} columns. The conversion rate data for these rows has some missing values: {{c02.null}} rows have no conversion rate recorded.

Among the sites listed, there are {{c01.distinct}} unique names, with {{c01.non_null}} non-null entries and {{c01.null}} null entries. This indicates that not all sites in the full dataset are represented here.

The conversion rates range from {{c02.min}} to {{c02.max}}, with an average of {{c02.mean}}. The median value, which gives a sense of central tendency without being influenced by extreme values, is {{c02.median}}.

These statistics provide insights into the distribution and variability of conversion rates across different sites. However, they only represent the data shown here; for a complete analysis, the full dataset should be considered.

- Caveat: This preview may not include all rows from the source table.
- Caveat: Statistics are based on the displayed rows only.

## 10. binary_flags — Yes/no flags stored as zero and one

*Focus:* Binary values have numeric means that are proportions.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a ticket resolution log

This preview shows {{rows.shown}} out of {{rows.total}} total rows, covering {{columns.count}} columns: 'ticket', 'resolved', and 'reopened'. The mean value for the 'resolved' column is {{c02.mean}}, indicating an average resolution time. For the 'reopened' column, there are {{c03.distinct}} unique values among non-NULL entries.

The 'ticket' column has {{c01.non_null}} non-null rows and {{c01.null}} null rows, suggesting that not all tickets have been assigned a value in this field. The distinct values for 'resolved' are {{c02.distinct}}, while the numeric range spans from {{c02.min}} to {{c02.max}}.

The median resolution time is {{c02.median}}, providing insight into typical resolution durations, and the mean of all non-null resolved times is {{c02.mean}}. Similarly, for 'reopened', there are {{c03.non_null}} non-null rows and {{c03.null}} null rows. The distinct values in this column total {{c03.distinct}}, with a numeric range from {{c03.min}} to {{c03.max}}.

These statistics give us an overview of the ticket resolution process, highlighting the variability and central tendency of both resolution times and reopening statuses.

- Caveat: This preview covers only {{rows.shown}} rows; for a complete analysis, consider reviewing all {{rows.total}} rows.
- Caveat: Column statistics are based on displayed rows only. For a full understanding, examine the entire dataset.

## 11. numeric_identifier_trap — Numeric IDs beside amounts

*Focus:* A numeric identifier is classified as numeric; averaging IDs is not useful.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is numeric. Among its {{c01.non_null}} non-NULL values, the minimum is {{c01.min}}, the maximum is {{c01.max}}, the mean is {{c01.mean}} and the median is {{c01.median}}. It has {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values in the displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a larger dataset

This preview includes {{rows.shown}} out of {{rows.total}} total rows, showing information about two columns: 'order_id' and 'amount'. The mean order ID is {{c01.mean}}, indicating the average value among non-NULL entries. There are {{c02.non_null}} non-null amounts shown, with a mean value of {{c02.mean}}.

The distinct values in 'order_id' total {{c01.distinct}}, while there are {{c02.distinct}} unique amount values. The minimum and maximum order IDs are {{c01.min}} and {{c01.max}}, respectively, with a median of {{c01.median}}. For amounts, the smallest non-null value is {{c02.min}} and the largest is {{c02.max}}, with a median of {{c02.median}}.

The preview covers only part of the dataset; there are {{rows.omitted}} rows not shown. This means that while these statistics reflect the displayed data, they may not fully represent the entire table.

- Caveat: Column 'order_id' has {{c01.non_null}} non-null values and {{c01.null}} null entries.
- Caveat: Column 'amount' has {{c02.non_null}} non-null values and {{c02.null}} null entries

## 12. mixed_scales — Percentages and headcounts

*Focus:* Similar numeric columns live on very different scales.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

The third column is numeric. Among its {{c03.non_null}} non-NULL values, the minimum is {{c03.min}}, the maximum is {{c03.max}}, the mean is {{c03.mean}} and the median is {{c03.median}}. It has {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a {{columns.count}}-column dataset

This preview includes {{rows.shown}} out of {{rows.total}} total rows, covering {{c01.non_null}} teams and {{c02.non_null}} percentages. The mean percentage shown is {{c02.mean}}, with the smallest non-null value being {{c02.min}} and the largest {{c02.max}}. There are also {{c03.non_null}} headcounts, averaging {{c03.mean}} across displayed rows.

The dataset contains three columns: 'team', which has {{c01.distinct}} unique values; 'percent', with a range from {{c02.min}} to {{c02.max}}, and an average of {{c02.mean}}; and 'headcount', ranging from {{c03.min}} to {{c03.max}} with an average of {{c03.mean}}.

Some rows may have missing data: {{c01.null}} teams, {{c02.null}} percentages, and {{c03.null}} headcounts are NULL. The preview covers only a portion of the full dataset, so these statistics reflect only the displayed rows.

- Caveat: The preview is incomplete; column statistics cover only the shown rows.
- Caveat: Column 'team' has {{c01.distinct}} unique values among the displayed rows.

## 13. duplicate_rows — Repeated responses

*Focus:* Distinct counts are smaller than non-NULL counts.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows in this preview show a mix of responses and scores

{{rows.shown}} rows are displayed, representing {{c01.non_null}} unique responses and {{c02.non_null}} numeric scores. Some rows have missing values: {{c01.null}} for the response column and {{c02.null}} for the score column.

The diversity of responses is captured by {{c01.distinct}}, indicating a variety of possible answers or comments, while the range of scores spans from {{c02.min}} to {{c02.max}}. The average score among non-null values is {{c02.mean}}, and the middle value when all scores are sorted is {{c02.median}}.

This snapshot gives us a glimpse into the data's variability, showing that both responses and scores exhibit a range of values. However, it’s important to note that this preview may not fully represent the entire dataset due to potential truncation.

- Caveat: The statistics provided are based on the displayed rows only; they do not cover the full dataset.
- Caveat: Some columns have missing data, which could affect the overall analysis of the score distribution

## 14. hostile_text — Hostile-looking text values

*Focus:* Prompt-injection text, HTML-like text and a spreadsheet formula are row data.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows in the preview

{{rows.shown}} out of {{rows.total}} total rows are shown here, covering {{columns.count}} columns. The preview includes data from two columns: 'label' and 'note'.

'label' is not NULL in {{c01.non_null}} rows, while it's NULL in {{c01.null}} rows. There are {{c01.distinct}} unique non-NULL values for this column among the displayed rows.

For 'note', there are {{c02.non_null}} rows with non-NULL data and {{c02.null}} rows where the value is NULL. The distinct count of non-NULL values in this column is {{c02.distinct}}.

This preview covers only a portion of the full dataset, so some statistics may not reflect the entire table's characteristics.

- Caveat: The preview includes only {{rows.shown}} rows out of {{rows.total}}, which might be incomplete.
- Caveat: Column statistics are based on the displayed rows and do not cover the entire dataset.

## 15. long_blobs — Long strings and binary payloads

*Focus:* Preview truncation and BLOB summarisation without leaking cell text to the prompt.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

The third column is not classified as numeric. It has {{c03.non_null}} non-NULL values, {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values among displayed rows.

### Model mode

**Rejected — The model draft has an invalid number of paragraphs**

Raw rejected content:

```json
{
  "headline": "[rows.shown] rows from a larger dataset",
  "paragraphs": [
    "[rows.shown] out of [rows.total] total rows are shown here. The preview covers [columns.count] columns: 'item', 'note', and 'payload'.",
    "'item' has [c01.non_null] non-NULL values, meaning it's not empty in that many rows. There are also [c01.null] NULL values where this column is missing.",
    "The distinct count for 'item' shows there are [c01.distinct] unique items among the displayed rows, indicating a variety of different entries or categories.",
    "'note' has [c02.non_null] non-NULL values and [c02.null] NULL values. This column seems to contain notes or comments in some but not all rows.",
    "For 'payload', there are [c03.non_null] non-NULL values, suggesting that this column holds meaningful data in a significant portion of the displayed rows. There are also [c03.null] NULL values where no payload is present.",
    "The distinct count for 'payload' at [c03.distinct] indicates there's a range of different payloads among the non-NULL entries."
  ],
  "caveats": [
    "This preview may be incomplete, as it only covers [rows.shown] rows out of [rows.total].",
    "Column statistics are based on the displayed rows and do not represent the full dataset."
  ]
}
```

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

**Rejected — paragraph 1 contains a literal number; all figures must use computed placeholders**

Raw rejected content:

```json
{
  "headline": "Class Attendance Report",
  "paragraphs": [
    "The class attendance report for the week shows that out of 30 students, 25 attended all sessions. The remaining five students missed one session each.",
    "Attendance was recorded as follows: 18 students were present in all sessions, 6 students had a single absence, and no student was absent more than once."
  ],
  "caveats": [
    "The data does not include any information on the reasons for absences or the specific dates of attendance.",
    "It is possible that some students may have attended but were not recorded due to technical issues with the attendance system."
  ]
}
```

## 17. all_null_column — A column that is entirely NULL

*Focus:* All-NULL column is not numeric; no value statistics may be invented.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is not classified as numeric. It has {{c02.non_null}} non-NULL values, {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values among displayed rows.

The third column is not classified as numeric. It has {{c03.non_null}} non-NULL values, {{c03.null}} NULL values and {{c03.distinct}} distinct non-NULL values among displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a {{rows.total}}-row dataset

This preview shows {{rows.shown}} out of {{rows.total}} total rows, across three columns: 'task', 'effort', and 'owner'. Each column's non-null values are counted to understand the data distribution.

'Task' has {{c01.non_null}} non-null entries and {{c01.null}} null entries. This means that in this preview, there are {{c01.distinct}} unique tasks listed among the rows shown.

For 'effort', we see {{c02.non_null}} non-null values and {{c02.null}} null entries. The distinct effort levels mentioned here total {{c02.distinct}}.

'Owner' has {{c03.non_null}} non-null entries, indicating that there are {{c03.distinct}} unique owners among the displayed rows.

These statistics provide a snapshot of the data's completeness and variety in this preview.

- Caveat: This is a complete preview of the dataset; no rows have been omitted from these column statistics.

## 18. one_row — A single displayed row

*Focus:* Every value statistic equals the one observed value; one row cannot show variation.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

**Rejected — paragraph 2 contains a literal number; all figures must use computed placeholders**

Raw rejected content:

```json
{
  "headline": "[rows.shown] rows in a preview of [rows.total] total",
  "paragraphs": [
    "[rows.shown] rows are shown from a larger dataset containing [rows.total] rows. This example covers [columns.count] columns, with [columns.numeric] being numeric.",
    "Column 'kpi' ('c01') has [c01.non_null] non-NULL values and [c01.null] NULLs among the displayed rows. It contains [c01.distinct] distinct non-NULL values.",
    "For column 'value' ('c02'), there are [c02.non_null] non-NULL values and [c02.null] NULLs in the shown data, with [c02.distinct] unique non-NULL values. The smallest value is [c02.min], the largest is [c02.max], and their average is [c02.mean].",
    "The median of 'value' ('c02') among the displayed rows is [c02.median], which gives us an idea of where the middle value lies when all non-NULL values are sorted."
  ],
  "caveats": [
    "This preview may be incomplete, as it only covers a subset of the total data.",
    "Column statistics reflect only the shown rows and do not account for omitted rows."
  ]
}
```

## 19. truncated_one_short — Almost complete but one row omitted

*Focus:* Even one omitted row triggers the incomplete notice and limits column statistics.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric. Because {{rows.omitted}} rows are outside the preview, every column statistic describes only the displayed rows.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

**Rejected — paragraph 2 contains a literal number; all figures must use computed placeholders**

Raw rejected content:

```json
{
  "headline": "[rows.shown] rows from a larger dataset",
  "paragraphs": [
    "[rows.shown] out of [rows.total] rows are shown in this preview, covering [columns.count] columns. The mean score among the displayed rows is [c02.mean].",
    "For the 'city' column (c01), there are [c01.non_null] non-NULL values and [c01.null] NULL values. This column has [c01.distinct] distinct city names.",
    "The 'score' column (c02) contains [c02.non_null] non-NULL numeric values, with the smallest being [c02.min] and the largest [c02.max]. The average score is [c02.mean], while the middle value when sorted is [c02.median].",
    "Note that this preview only covers a portion of the full dataset. Therefore, statistics like mean scores may not reflect the entire set."
  ],
  "caveats": [
    "This example preview includes only [rows.shown] rows from [rows.total], so some data is omitted.",
    "Column statistics are based on the displayed rows and do not represent the full dataset."
  ]
}
```

## 20. constant_values — A constant numeric column

*Focus:* No variation: min, max, median and mean coincide and distinct is one.

### Statistics-only baseline

### Statistics-only summary: {{rows.shown}} of {{rows.total}} rows

The preview includes {{rows.shown}} of the source's {{rows.total}} rows across {{columns.count}} columns; {{columns.numeric}} columns qualify as numeric.

The first column is not classified as numeric. It has {{c01.non_null}} non-NULL values, {{c01.null}} NULL values and {{c01.distinct}} distinct non-NULL values among displayed rows.

The second column is numeric. Among its {{c02.non_null}} non-NULL values, the minimum is {{c02.min}}, the maximum is {{c02.max}}, the mean is {{c02.mean}} and the median is {{c02.median}}. It has {{c02.null}} NULL values and {{c02.distinct}} distinct non-NULL values in the displayed rows.

### Model mode

*Accepted from `qwen2.5:7b`.*

### {{rows.shown}} rows from a larger dataset

{{rows.shown}} out of {{rows.total}} rows are shown here, covering {{columns.count}} columns. The preview focuses on two key columns: 'group' and 'score'.

'group' has {{c01.non_null}} non-NULL values and {{c01.null}} NULLs among the displayed rows. There are {{c01.distinct}} unique groups represented.

For 'score', there are {{c02.non_null}} non-NULL values and {{c02.null}} NULLs in the shown data. The numeric range spans from {{c02.min}} to {{c02.max}}, with an average score of {{c02.mean}}.

The median score, which gives us a sense of central tendency, is {{c02.median}}. This summary provides insights into the distribution and variability within these columns.

- Caveat: This preview covers only {{rows.shown}} rows; for a complete picture, consider reviewing the full dataset.
- Caveat: Column statistics reflect values in the displayed rows only, so they may not fully represent the entire dataset.

