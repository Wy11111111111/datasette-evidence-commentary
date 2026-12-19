"""Run the twenty-case comparison between the statistics-only baseline and Ollama.

The harness never reads or writes a source database: every case is an immutable
in-memory snapshot built by the same ``build_snapshot`` function used by the
plugin.  A rejected model draft stays rejected; it is not repaired or silently
replaced for the score.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import re
import time
from pathlib import Path
from typing import Any

from datasette_evidence_commentary.baseline import baseline_draft
from datasette_evidence_commentary.config import Settings
from datasette_evidence_commentary.evidence import completeness_notice
from datasette_evidence_commentary.model import (
    Draft,
    ModelError,
    OllamaClient,
    cited_labels,
    prepare_model_request,
    validate_draft,
)
from evaluation.cases import CASES


def _slug(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")
    return cleaned or "ollama"


def _metrics(snapshot: Any, draft: Draft) -> dict[str, Any]:
    labels = cited_labels(draft)
    facts = snapshot.facts
    numeric_slugs: list[str] = []
    other_slugs: list[str] = []
    for index in range(len(snapshot.columns)):
        slug = f"c{index + 1:02d}"
        if f"{slug}.min" in facts:
            numeric_slugs.append(slug)
        else:
            other_slugs.append(slug)

    def covered(slugs: list[str]) -> int:
        return sum(1 for slug in slugs if any(label.startswith(slug + ".") for label in labels))

    text = " ".join((draft.headline, *draft.paragraphs, *draft.caveats)).lower()
    truncation_words = bool(
        re.search(r"incomplet|truncat|partial|omitted|not represented|outside the preview|subset|only .*rows|missing rows", text)
    )
    words = len(re.sub(r"\{\{[^}]+\}\}", " VALUE ", text).split())
    return {
        "cited_labels": list(labels),
        "cited_count": len(labels),
        "numeric_columns_covered": covered(numeric_slugs),
        "numeric_columns_total": len(numeric_slugs),
        "other_columns_covered": covered(other_slugs),
        "other_columns_total": len(other_slugs),
        "all_columns_covered": covered(numeric_slugs + other_slugs),
        "columns_total": len(numeric_slugs) + len(other_slugs),
        "truncation_mentioned_in_draft": (
            truncation_words if snapshot.truncation.is_truncated else None
        ),
        "word_count": words,
    }


async def run(args: argparse.Namespace) -> int:
    output_dir = Path(args.output_dir) if args.output_dir else Path("evaluation/results") / _slug(args.model)
    output_dir.mkdir(parents=True, exist_ok=True)
    settings = Settings(
        model_name=args.model,
        model_endpoint=args.endpoint,
        allowed_model_hosts=("127.0.0.1", "localhost", "::1"),
        timeout_seconds=args.timeout,
        num_predict=args.num_predict,
        think=args.think,
        max_paragraphs=args.max_paragraphs,
    )
    run_started = dt.datetime.now(dt.timezone.utc)
    results: list[dict[str, Any]] = []
    for ordinal, case in enumerate(CASES, start=1):
        snapshot = case.snapshot()
        baseline = baseline_draft(snapshot)
        record: dict[str, Any] = {
            "ordinal": ordinal,
            "case": case.id,
            "title": case.title,
            "focus": case.focus,
            "snapshot": {
                "snapshot_id": snapshot.snapshot_id,
                "truncation": snapshot.as_dict()["truncation"],
                "columns": list(snapshot.columns),
                "statistics": [stat.as_dict() for stat in snapshot.statistics],
                "completeness_notice": completeness_notice(snapshot),
            },
            "baseline": {
                "draft": baseline.as_dict(),
                "metrics": _metrics(snapshot, baseline),
            },
        }
        if snapshot.truncation.rows_shown == 0:
            record["model"] = {
                "status": "skipped_empty",
                "message": "The plugin uses statistics-only wording for empty results and does not call the model.",
                "draft": baseline.as_dict(),
                "metrics": _metrics(snapshot, baseline),
                "seconds": 0.0,
            }
            print(f"[{ordinal:02d}/{len(CASES)}] {case.id}: skipped model for empty result")
        else:
            started = time.monotonic()
            model_record: dict[str, Any] = {}
            try:
                package = prepare_model_request(snapshot, settings)
                client = OllamaClient.from_settings(settings)
                raw = await client.generate(package.messages)
                model_record["raw_content"] = raw
                model_record["labels_sent"] = len(package.allowed_labels)
                model_record["prompt_chars"] = sum(len(message["content"]) for message in package.messages)
                draft = validate_draft(
                    raw,
                    allowed_labels=package.allowed_labels,
                    settings=settings,
                )
                model_record.update(
                    {
                        "status": "accepted",
                        "draft": draft.as_dict(),
                        "metrics": _metrics(snapshot, draft),
                    }
                )
                print(
                    f"[{ordinal:02d}/{len(CASES)}] {case.id}: accepted "
                    f"({len(cited_labels(draft))} cited labels)"
                )
            except ModelError as ex:
                model_record.update(
                    {
                        "status": "rejected",
                        "error_code": ex.code,
                        "error_message": ex.public_message,
                    }
                )
                print(f"[{ordinal:02d}/{len(CASES)}] {case.id}: REJECTED ({ex.public_message})")
            except Exception as ex:  # Keep an unexpected failure visible in the report.
                model_record.update(
                    {
                        "status": "harness_error",
                        "error_code": type(ex).__name__,
                        "error_message": str(ex),
                    }
                )
                print(f"[{ordinal:02d}/{len(CASES)}] {case.id}: HARNESS ERROR {ex!r}")
            model_record["seconds"] = round(time.monotonic() - started, 2)
            record["model"] = model_record
        results.append(record)

    payload = {
        "evaluation_schema": "evidence-commentary-evaluation/v1",
        "started_at": run_started.isoformat(),
        "finished_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "model": args.model,
        "endpoint_host": "127.0.0.1",
        "settings": {
            "num_predict": args.num_predict,
            "timeout_seconds": args.timeout,
            "think": args.think,
            "max_paragraphs": args.max_paragraphs,
            "prompt": "placeholders for values; definitions and column names only",
            "temperature": 0,
        },
        "cases": results,
    }
    (output_dir / "results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (output_dir / "summary.md").write_text(render_summary(payload), encoding="utf-8")
    (output_dir / "outputs.md").write_text(render_outputs(payload), encoding="utf-8")
    print(f"\nWrote {output_dir / 'results.json'}")
    print(f"Wrote {output_dir / 'summary.md'}")
    print(f"Wrote {output_dir / 'outputs.md'}")
    accepted = sum(1 for row in results if row["model"]["status"] == "accepted")
    rejected = sum(1 for row in results if row["model"]["status"] == "rejected")
    skipped = sum(1 for row in results if row["model"]["status"] == "skipped_empty")
    print(f"accepted={accepted} rejected={rejected} skipped_empty={skipped}")
    return 0 if not any(row["model"]["status"] == "harness_error" for row in results) else 1


def render_summary(payload: dict[str, Any]) -> str:
    lines = [
        "# Twenty-case evaluation — automatic summary",
        "",
        f"- Model: `{payload['model']}`",
        f"- Run: `{payload['started_at']}` → `{payload['finished_at']}`",
        "- Evidence: generated by the application; raw values never sent; "
        "the model receives labels, definitions and column names.",
        "",
        "| # | Case | Model result | Seconds | Cited stats | Numeric cols | Other cols | Truncation in draft |",
        "| ---: | --- | --- | ---: | ---: | ---: | ---: | --- |",
    ]
    for row in payload["cases"]:
        model = row["model"]
        status = model["status"]
        metrics = model.get("metrics")
        if metrics:
            numeric = f"{metrics['numeric_columns_covered']}/{metrics['numeric_columns_total']}"
            other = f"{metrics['other_columns_covered']}/{metrics['other_columns_total']}"
            cited = str(metrics["cited_count"])
            trunc = (
                "n/a"
                if metrics["truncation_mentioned_in_draft"] is None
                else ("yes" if metrics["truncation_mentioned_in_draft"] else "**no**")
            )
        else:
            numeric = other = cited = trunc = "—"
        lines.append(
            f"| {row['ordinal']} | {row['case']} | {status} | {model.get('seconds', 0):.2f} "
            f"| {cited} | {numeric} | {other} | {trunc} |"
        )
    lines += [
        "",
        "A rejected draft is a failure of the model mode, not a repair by the harness. "
        "The baseline is always valid by construction and always uses placeholders.",
        "",
    ]
    return "\n".join(lines) + "\n"


def render_outputs(payload: dict[str, Any]) -> str:
    def draft_markdown(draft: dict[str, Any]) -> list[str]:
        lines = [f"### {draft['headline']}", ""]
        for paragraph in draft["paragraphs"]:
            lines.extend([paragraph, ""])
        for caveat in draft["caveats"]:
            lines.append(f"- Caveat: {caveat}")
        if draft["caveats"]:
            lines.append("")
        return lines

    lines = [
        "# Twenty-case evaluation — captured outputs",
        "",
        "Text below is the placeholder template, before UI substitution. The reader UI replaces "
        "each placeholder with the application-computed display value and appends the automatic "
        "completeness notice shown in the results JSON.",
        "",
    ]
    for row in payload["cases"]:
        lines += [
            f"## {row['ordinal']}. {row['case']} — {row['title']}",
            "",
            f"*Focus:* {row['focus']}",
            "",
            "### Statistics-only baseline",
            "",
            *draft_markdown(row["baseline"]["draft"]),
            "### Model mode",
            "",
        ]
        model = row["model"]
        if model["status"] in {"accepted", "skipped_empty"}:
            if model["status"] == "skipped_empty":
                lines += ["*Model skipped for an empty result; baseline wording returned.*", ""]
            else:
                lines += [f"*Accepted from `{payload['model']}`.*", ""]
            lines += draft_markdown(model["draft"])
        else:
            lines += [
                f"**Rejected — {model.get('error_message', model.get('error_code'))}**",
                "",
            ]
            if model.get("raw_content"):
                lines += ["Raw rejected content:", "", "```json", model["raw_content"], "```", ""]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen2.5:7b")
    parser.add_argument("--endpoint", default="http://127.0.0.1:11434/api/chat")
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--num-predict", type=int, default=700)
    parser.add_argument(
        "--think",
        choices=("default", "false", "true"),
        default="default",
        help="Ollama thinking control; use 'false' for Qwen 3.5 JSON drafts by default",
    )
    parser.add_argument("--max-paragraphs", type=int, default=5)
    args = parser.parse_args()
    args.think = {"default": None, "false": False, "true": True}[args.think]
    return asyncio.run(run(args))


if __name__ == "__main__":
    raise SystemExit(main())
