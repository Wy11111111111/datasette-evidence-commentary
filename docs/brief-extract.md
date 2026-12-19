# Project brief as understood from the supplied advert

Source: supplied Word document **“A2 - Datasette - Evidence-linked result
commentary Job Advert (1).docx”**, Godiva Digital Labs placement pack, 2026
cohort. This is a working extract for the team; refer to the original advert for
formal placement terms.

## Project

Datasette plugin: compute statistics for a small query result and produce a
plain-language explanation for a non-technical reader. Trust is the central
problem.

## Three hard limits

1. Every number a reader sees must come from the application's own calculation,
   not be invented by the model.
2. The explanatory text must be editable by a person before it is used.
3. The plugin must never write anything to the database.

## Deliverables

- Output renderer plus explicit reader action requesting commentary on a bounded
  result.
- Deterministic Python/SQL statistics, stable labels, written definition per
  statistic.
- Bounded request to an institution-approved model endpoint; strictly validate
  the response against those labels.
- Show actual displayed row count and a truncation notice wherever incomplete.
- Editable commentary page with export, carrying the statistic set the wording
  came from.
- Fixture tests covering empty, truncated and hostile values; runnable offline.
- Twenty-case comparison with a statistics-only, no-model baseline; report where
  the baseline is better.
- Rotating pair work, reciprocal PR review, student-led stand-ups and the weekly
  90-minute supervision.

## Team/work notes in the advert

- Four to six students; rotating pairs; one small team-owned repository, data and
  runtime.
- Daily stand-ups are student-led; supervisors read blocker notes and attend
  selected sessions.
- Weekly board update fields: release reference, criteria met, criteria failing,
  demonstration link, request count, principal risk and next decision.
- Model access is through an institution-approved account; no personal
  subscription or bank card is expected.
- Upstream Datasette is Apache-2.0 and pinned at a recorded commit/version;
  licence review is required.
- Placement does not guarantee a job; official university channels confirm
  dates, module code and eligibility. This extract creates no institutional or
  legal commitment.
