(function () {
  "use strict";

  const dataElement = document.getElementById("evidence-data");
  if (!dataElement) {
    return;
  }

  let evidence;
  try {
    evidence = JSON.parse(dataElement.textContent);
  } catch (error) {
    return;
  }

  const facts = Object.fromEntries(
    (evidence.statistics || []).map((statistic) => [statistic.label, statistic])
  );
  const fields = Array.from(document.querySelectorAll("[data-draft-field]"));
  const headlineField = document.querySelector('[data-draft-field="headline"]');
  const validationMessage = document.getElementById("validation-message");
  const approveButton = document.getElementById("approve-button");
  const approvalState = document.getElementById("approval-state");
  const exportButtons = Array.from(document.querySelectorAll("[data-export]"));
  const previewHeadline = document.getElementById("preview-headline");
  const previewParagraphs = document.getElementById("preview-paragraphs");
  const previewCaveats = document.getElementById("preview-caveats");
  const readerHint = document.getElementById("reader-hint");
  const editToggle = document.getElementById("edit-toggle");
  const editorPanel = document.getElementById("editor-panel");
  const editorLayout = document.getElementById("editor-layout");
  const contextStatus = document.getElementById("context-status");
  const regenerateForms = Array.from(
    document.querySelectorAll("form[data-regenerate-form]")
  );
  const tokenPattern = /\{\{([a-z0-9_.]+)\}\}/g;

  let approved = false;
  let editing = false;
  let dirty = false;
  let lastActiveField = headlineField;

  function normalise(text) {
    return String(text).split(/\s+/).filter(Boolean).join(" ");
  }

  function collectDraft() {
    const paragraphs = [];
    const caveats = [];
    fields.forEach((field) => {
      if (field.dataset.draftField === "paragraph") {
        paragraphs.push(normalise(field.value));
      } else if (field.dataset.draftField === "caveat") {
        const value = normalise(field.value);
        if (value) {
          caveats.push(value);
        }
      }
    });
    return {
      headline: normalise(headlineField ? headlineField.value : ""),
      paragraphs,
      caveats,
    };
  }

  function scanText(text, displayName, maxLength, optional) {
    if (!text) {
      if (optional) {
        return { labels: [] };
      }
      return { error: displayName + " cannot be empty." };
    }
    if (maxLength && text.length > maxLength) {
      return {
        error:
          displayName +
          " is longer than its " +
          maxLength +
          "-character limit.",
      };
    }
    const labels = [];
    let match;
    tokenPattern.lastIndex = 0;
    while ((match = tokenPattern.exec(text)) !== null) {
      const label = match[1];
      if (!Object.prototype.hasOwnProperty.call(facts, label)) {
        return {
          error:
            displayName +
            " uses {{" +
            label +
            "}}, which is not in this evidence snapshot. Choose a listed placeholder.",
        };
      }
      labels.push(label);
    }
    const remainder = text.replace(tokenPattern, "");
    if (remainder.indexOf("{") !== -1 || remainder.indexOf("}") !== -1) {
      return {
        error:
          displayName +
          " has a malformed placeholder. Use double curly braces exactly as shown in the list.",
      };
    }
    if (remainder.indexOf("<") !== -1 || remainder.indexOf(">") !== -1) {
      return {
        error:
          displayName +
          " contains HTML-like angle brackets. The reader view is plain text only.",
      };
    }
    if (/\p{N}/u.test(remainder)) {
      return {
        error:
          displayName +
          " contains a literal numeral. Replace raw numbers with a computed statistic placeholder.",
      };
    }
    if (/\p{C}/u.test(remainder)) {
      return {
        error: displayName + " contains an invisible control character.",
      };
    }
    return { labels };
  }

  function validateDraft(draft) {
    const allLabels = [];
    const checks = [
      [
        draft.headline,
        "Headline",
        headlineField ? headlineField.maxLength : null,
        false,
      ],
    ];
    const paragraphFields = fields.filter(
      (field) => field.dataset.draftField === "paragraph"
    );
    if (draft.paragraphs.length === 0) {
      return { ok: false, error: "Add at least one paragraph." };
    }
    draft.paragraphs.forEach((paragraph, index) => {
      const source = paragraphFields[index];
      checks.push([
        paragraph,
        "Paragraph " + (index + 1),
        source ? source.maxLength : null,
        false,
      ]);
    });
    const caveatFields = fields.filter(
      (field) => field.dataset.draftField === "caveat"
    );
    draft.caveats.forEach((caveat, index) => {
      const source = caveatFields[index];
      checks.push([
        caveat,
        "Caveat " + (index + 1),
        source ? source.maxLength : null,
        true,
      ]);
    });
    for (const [text, displayName, maxLength, optional] of checks) {
      const result = scanText(text, displayName, maxLength, optional);
      if (result.error) {
        return { ok: false, error: result.error };
      }
      allLabels.push(...result.labels);
    }
    if (allLabels.length === 0) {
      return {
        ok: false,
        error:
          "Cite at least one computed statistic with a placeholder before approving this wording.",
      };
    }
    const uniqueLabels = [];
    allLabels.forEach((label) => {
      if (uniqueLabels.indexOf(label) === -1) {
        uniqueLabels.push(label);
      }
    });
    return { ok: true, labels: uniqueLabels };
  }

  function appendResolved(element, text) {
    const fragment = document.createDocumentFragment();
    let lastIndex = 0;
    let match;
    const expression = /\{\{([a-z0-9_.]+)\}\}/g;
    while ((match = expression.exec(text)) !== null) {
      if (match.index > lastIndex) {
        fragment.appendChild(
          document.createTextNode(text.slice(lastIndex, match.index))
        );
      }
      const fact = facts[match[1]];
      if (fact) {
        const span = document.createElement("span");
        span.className = "computed-value";
        span.dataset.label = match[1];
        span.title = fact.definition;
        span.textContent = fact.display;
        fragment.appendChild(span);
      } else {
        fragment.appendChild(document.createTextNode(match[0]));
      }
      lastIndex = expression.lastIndex;
    }
    if (lastIndex < text.length) {
      fragment.appendChild(document.createTextNode(text.slice(lastIndex)));
    }
    element.replaceChildren(fragment);
  }

  function renderPreview(draft) {
    appendResolved(previewHeadline, draft.headline || "Your headline will appear here.");
    const paragraphFragment = document.createDocumentFragment();
    draft.paragraphs.forEach((paragraph) => {
      const element = document.createElement("p");
      appendResolved(element, paragraph);
      paragraphFragment.appendChild(element);
    });
    previewParagraphs.replaceChildren(paragraphFragment);
    if (draft.caveats.length && previewCaveats) {
      previewCaveats.hidden = false;
      const heading = document.createElement("h3");
      heading.textContent = "Caveats from the draft";
      const list = document.createElement("ul");
      draft.caveats.forEach((caveat) => {
        const item = document.createElement("li");
        appendResolved(item, caveat);
        list.appendChild(item);
      });
      previewCaveats.replaceChildren(heading, list);
    } else if (previewCaveats) {
      previewCaveats.hidden = true;
      previewCaveats.replaceChildren();
    }
  }

  function updateReviewStatus() {
    if (!contextStatus) {
      return;
    }
    let label = "Awaiting approval";
    if (approved) {
      label = "Approved in this browser";
    } else if (dirty) {
      label = "Manual edits need approval";
    }
    contextStatus.textContent = label;
    contextStatus.classList.toggle("is-approved", approved);
  }

  function updateReaderHint() {
    if (!readerHint) {
      return;
    }
    if (approved) {
      readerHint.textContent = "Approved. Export with its evidence sheet is enabled.";
    } else if (editing) {
      readerHint.textContent = "Updates as you edit. Invalid wording is never shown.";
    } else {
      readerHint.textContent =
        "Review the complete report. Select Edit report to change wording.";
    }
  }

  function setApproval(uiApproved) {
    approved = Boolean(uiApproved);
    exportButtons.forEach((button) => {
      button.disabled = !approved;
    });
    if (approveButton) {
      approveButton.textContent = approved ? "Wording approved" : "Approve wording";
    }
    if (approvalState) {
      approvalState.textContent = approved
        ? "Approved in this browser. Export is enabled."
        : "Not yet approved";
      approvalState.classList.toggle("is-approved", approved);
    }
    updateReviewStatus();
    updateReaderHint();
  }

  function evaluate(resetApproval) {
    if (resetApproval) {
      setApproval(false);
    }
    const draft = collectDraft();
    const result = validateDraft(draft);
    if (!validationMessage) {
      return result;
    }
    validationMessage.classList.remove("is-valid", "is-invalid");
    if (result.ok) {
      // Only wording that passes the evidence check can reach the reader view.
      // An in-progress invalid edit leaves the last valid preview in place.
      renderPreview(draft);
      updateReaderHint();
      validationMessage.classList.add("is-valid");
      validationMessage.textContent = approved
        ? "Wording approved. Exports now include this wording, the automatic notice, and the full evidence snapshot."
        : "Wording passes the evidence check. Every figure is linked to a computed statistic. Approve it to enable export.";
      if (approveButton) {
        approveButton.disabled = approved;
      }
    } else {
      if (readerHint) {
        readerHint.textContent = "Showing the last valid wording";
      }
      validationMessage.classList.add("is-invalid");
      validationMessage.textContent = result.error;
      if (approveButton) {
        approveButton.disabled = true;
      }
      if (approved) {
        setApproval(false);
      }
    }
    return result;
  }

  fields.forEach((field) => {
    field.addEventListener("focus", function () {
      lastActiveField = field;
    });
    field.addEventListener("input", function () {
      lastActiveField = field;
      dirty = true;
      evaluate(true);
      updateReviewStatus();
    });
  });

  function setEditing(next) {
    const nextEditing = Boolean(next);
    if (nextEditing === editing) {
      return;
    }
    if (!nextEditing) {
      const check = validateDraft(collectDraft());
      if (!check.ok) {
        evaluate(false);
        if (validationMessage && typeof validationMessage.scrollIntoView === "function") {
          validationMessage.scrollIntoView({ block: "nearest" });
        }
        return;
      }
    }
    editing = nextEditing;
    if (editorPanel) {
      editorPanel.hidden = !editing;
    }
    if (editorLayout) {
      editorLayout.classList.toggle("is-editing", editing);
    }
    document.body.classList.toggle("is-editing-report", editing);
    if (editToggle) {
      editToggle.textContent = editing ? "Done editing" : "Edit report";
      editToggle.setAttribute("aria-expanded", editing ? "true" : "false");
    }
    updateReaderHint();
    if (editing && headlineField) {
      headlineField.focus();
    } else if (!editing && editToggle) {
      editToggle.focus();
    }
  }

  if (editToggle) {
    editToggle.addEventListener("click", function () {
      setEditing(!editing);
    });
  }

  regenerateForms.forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!dirty && !approved) {
        return;
      }
      const warning = dirty
        ? "Regenerating will replace your manual edits and require approval again. Continue?"
        : "Regenerating will replace the approved wording and require approval again. Continue?";
      if (!window.confirm(warning)) {
        event.preventDefault();
      }
    });
  });

  if (approveButton) {
    approveButton.addEventListener("click", function () {
      const result = evaluate(false);
      if (!result.ok) {
        return;
      }
      setApproval(true);
      evaluate(false);
    });
  }

  document.querySelectorAll(".token-insert").forEach((button) => {
    button.addEventListener("click", function () {
      const active = document.activeElement;
      const target =
        active && active.matches && active.matches("[data-draft-field]")
          ? active
          : lastActiveField && document.body.contains(lastActiveField)
            ? lastActiveField
            : headlineField;
      if (!target) {
        return;
      }
      const token = "{{" + button.dataset.token + "}}";
      const start =
        typeof target.selectionStart === "number"
          ? target.selectionStart
          : target.value.length;
      const end =
        typeof target.selectionEnd === "number" ? target.selectionEnd : start;
      const nextLength = target.value.length - (end - start) + token.length;
      if (target.maxLength > 0 && nextLength > target.maxLength) {
        if (validationMessage) {
          validationMessage.classList.remove("is-valid");
          validationMessage.classList.add("is-invalid");
          validationMessage.textContent =
            "There is not enough room in that field for this placeholder. Remove some wording or use a shorter field.";
        }
        return;
      }
      target.value = target.value.slice(0, start) + token + target.value.slice(end);
      lastActiveField = target;
      target.focus();
      const caret = start + token.length;
      if (typeof target.setSelectionRange === "function") {
        target.setSelectionRange(caret, caret);
      }
      target.dispatchEvent(new Event("input", { bubbles: true }));
    });
  });

  function resolvedText(template) {
    return template.replace(/\{\{([a-z0-9_.]+)\}\}/g, function (whole, label) {
      return facts[label] ? facts[label].display : whole;
    });
  }

  function currentResolvedDraft() {
    const draft = collectDraft();
    return {
      headline: resolvedText(draft.headline),
      paragraphs: draft.paragraphs.map(resolvedText),
      caveats: draft.caveats.map(resolvedText),
      completeness_notice: evidence.completeness_notice || "",
    };
  }

  function runInfo() {
    const meta = evidence.commentary || {};
    const mode = meta.mode || "ollama";
    return {
      mode: mode,
      method:
        meta.method ||
        (mode === "ollama"
          ? "Ollama (AI-generated)"
          : "Fixed template (statistics-only)"),
      model_name: meta.model_name || "",
      model_called:
        typeof meta.model_called === "boolean"
          ? meta.model_called
          : mode === "ollama",
      draft_source: meta.draft_source || "",
    };
  }

  function exportObject(result) {
    const draft = collectDraft();
    const exportedAt = new Date().toISOString();
    return {
      export_schema: "evidence-commentary-export/v1",
      exported_at: exportedAt,
      approval: {
        approved_in_browser: true,
        note: "Export was generated only after the reader approved the edited wording in the browser.",
      },
      source: evidence.source,
      generation: runInfo(),
      snapshot_id: evidence.snapshot_id,
      snapshot_generated_at: evidence.generated_at,
      commentary: {
        headline: resolvedText(draft.headline),
        paragraphs: draft.paragraphs.map(resolvedText),
        caveats: draft.caveats.map(resolvedText),
        completeness_notice: evidence.completeness_notice || "",
      },
      placeholder_template: draft,
      cited_statistics: result.labels.map((label) => facts[label]),
      statistics: evidence.statistics,
      truncation: evidence.truncation,
      evidence_snapshot: evidence,
    };
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function mdText(value) {
    return String(value).replace(/([\\`*_{}\[\]<>])/g, "\\$1");
  }

  function mdCell(value) {
    return mdText(value).replace(/\|/g, "\\|").replace(/\r?\n/g, " ");
  }

  function fileBase() {
    const raw =
      evidence.source.database +
      "-" +
      evidence.source.table.replace(/\.csv$/i, "");
    const safe = raw
      .replace(/[^\p{L}\p{N}._-]+/gu, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, 70);
    return "evidence-commentary-" + (safe || "result");
  }

  function buildMarkdown(result, exportedAt) {
    const commentary = currentResolvedDraft();
    const run = runInfo();
    const lines = ["# " + mdText(commentary.headline), ""];
    commentary.paragraphs.forEach(function (paragraph) {
      lines.push(mdText(paragraph), "");
    });
    if (commentary.caveats.length) {
      lines.push("## Caveats from the approved draft", "");
      commentary.caveats.forEach(function (caveat) {
        lines.push("- " + mdText(caveat));
      });
      lines.push("");
    }
    lines.push("## Automatic completeness notice", "");
    lines.push(mdText(commentary.completeness_notice), "");
    lines.push("## Evidence sheet", "");
    lines.push("- **Source:** " + mdCell(evidence.source.database + " / " + evidence.source.table));
    lines.push("- **Generation method:** " + mdCell(run.method));
    lines.push(
      "- **Model:** " +
        (run.model_called
          ? "`" + mdText(run.model_name) + "` (Ollama)"
          : "not called (configured `" + mdText(run.model_name) + "`)")
    );
    lines.push("- **Draft origin:** " + mdCell(run.draft_source));
    lines.push("- **Snapshot:** `" + evidence.snapshot_id + "`");
    lines.push("- **Snapshot generated:** " + evidence.generated_at);
    lines.push("- **Exported after approval:** " + exportedAt);
    lines.push("- **Wording approved:** yes, in the browser");
    lines.push("");
    lines.push("### Statistics cited in the approved wording", "");
    result.labels.forEach(function (label) {
      const fact = facts[label];
      lines.push(
        "- `" +
          fact.label +
          "` = " +
          fact.display +
          " — " +
          mdText(fact.definition)
      );
    });
    lines.push("");
    lines.push("### Complete statistic set carried by this export", "");
    lines.push("| Label | Column | Displayed value | Raw value | Definition |");
    lines.push("| --- | --- | ---: | ---: | --- |");
    evidence.statistics.forEach(function (fact) {
      lines.push(
        "| `" +
          fact.label +
          "` | " +
          mdCell(fact.column_name === null ? "—" : fact.column_name) +
          " | " +
          fact.display +
          " | " +
          String(fact.value) +
          " | " +
          mdCell(fact.definition) +
          " |"
      );
    });
    lines.push("");
    lines.push(
      "Every highlighted figure in the wording above was substituted by the application from a computed statistic. Raw values are included so the display rounding can be audited."
    );
    lines.push("");
    return lines.join("\n");
  }

  function exportCss() {
    return [
      "*{box-sizing:border-box}body{margin:0;background:#f1ede3;color:#17261f;font:16px/1.65 system-ui,'Segoe UI',sans-serif}",
      "main{max-width:860px;margin:36px auto;padding:0 20px}.paper{background:#fffefa;border:1px solid #d8d3c5;border-radius:16px;padding:42px 48px;box-shadow:0 16px 42px rgba(28,41,34,.08)}",
      ".kicker{color:#0e6d59;font-size:.72rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase}h1,h2{font-family:Georgia,'Times New Roman',serif;line-height:1.15}h1{font-size:2.3rem;letter-spacing:-.025em;margin:.3em 0 .65em}p{font-family:Georgia,'Times New Roman',serif;font-size:1.06rem;line-height:1.75}",
      ".v{display:inline-block;padding:0 5px;color:#064e40;background:#d8f1e5;border-bottom:1px solid #62b393;border-radius:4px;font-family:system-ui,sans-serif;font-size:.93em;font-weight:700;white-space:nowrap}",
      ".notice{margin-top:24px;padding:15px 18px;border:1px solid #e2dac2;border-radius:10px;background:#f4f0df;color:#4d472e}.notice strong{display:block;font-size:.7rem;letter-spacing:.1em;text-transform:uppercase;margin-bottom:4px}.notice p{font-size:.94rem;margin:0}",
      ".caveats{padding:13px 17px;border-left:3px solid #d38a2e;background:#fff4de;border-radius:0 8px 8px 0;margin:18px 0}.caveats h2{font-size:.72rem;font-family:system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;margin:0 0 5px;color:#6e4a1c}.caveats li{font-family:Georgia,serif;margin:3px 0}",
      ".sheet{margin-top:34px;padding-top:24px;border-top:1px solid #d8d3c5}.sheet h2{font-size:1.5rem;margin:0 0 8px}.meta{color:#69786f;font-size:.8rem;overflow-wrap:anywhere}table{width:100%;border-collapse:collapse;margin:16px 0;font-size:.78rem}th,td{padding:8px 9px;border-bottom:1px solid #e6e0d3;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{background:#f4f0e5;font-size:.66rem;letter-spacing:.07em;text-transform:uppercase}td:first-child{white-space:nowrap}code{font-family:Consolas,monospace;font-size:.9em;color:#123d33}.num{color:#0e6d59;font-weight:700;white-space:nowrap}",
      ".foot{margin-top:24px;color:#69786f;font-size:.74rem;line-height:1.6}details{margin-top:18px}summary{cursor:pointer;color:#123d33;font-weight:700;font-size:.82rem}pre{white-space:pre-wrap;word-break:break-word;background:#f1ede3;border-radius:8px;padding:12px;font-size:.7rem;max-height:480px;overflow:auto}",
      "@media(max-width:640px){.paper{padding:26px 20px;border-radius:10px}h1{font-size:1.8rem}main{margin:16px auto}table{display:block;overflow-x:auto}.sheet{overflow-x:auto}}",
      "@media print{body{background:#fff}main{margin:0;max-width:none;padding:0}.paper{border:none;box-shadow:none;padding:20px}details{display:none}}",
    ].join("\n");
  }

  function resolvedToHtml(text) {
    const expression = /\{\{([a-z0-9_.]+)\}\}/g;
    let output = "";
    let lastIndex = 0;
    let match;
    while ((match = expression.exec(text)) !== null) {
      output += escapeHtml(text.slice(lastIndex, match.index));
      const fact = facts[match[1]];
      if (fact) {
        output +=
          '<span class="v" title="' +
          escapeHtml(fact.definition) +
          '">' +
          escapeHtml(fact.display) +
          "</span>";
      } else {
        output += escapeHtml(match[0]);
      }
      lastIndex = expression.lastIndex;
    }
    output += escapeHtml(text.slice(lastIndex));
    return output;
  }

  function buildHtml(result, exportedAt) {
    const draft = collectDraft();
    const run = runInfo();
    const lines = [
      "<!DOCTYPE html>",
      '<html lang="en">',
      "<head>",
      '<meta charset="utf-8">',
      '<meta name="viewport" content="width=device-width, initial-scale=1">',
      "<title>" + escapeHtml(resolvedText(draft.headline)) + "</title>",
      "<style>" + exportCss() + "</style>",
      "</head>",
      "<body>",
      "<main>",
      '<article class="paper">',
      '<div class="kicker">Evidence-linked commentary</div>',
      "<h1>" + resolvedToHtml(draft.headline) + "</h1>",
    ];
    draft.paragraphs.forEach(function (paragraph) {
      lines.push("<p>" + resolvedToHtml(paragraph) + "</p>");
    });
    if (draft.caveats.length) {
      lines.push('<aside class="caveats"><h2>Caveats from the approved draft</h2><ul>');
      draft.caveats.forEach(function (caveat) {
        lines.push("<li>" + resolvedToHtml(caveat) + "</li>");
      });
      lines.push("</ul></aside>");
    }
    lines.push('<aside class="notice"><strong>Automatic completeness notice</strong>');
    lines.push("<p>" + escapeHtml(evidence.completeness_notice || "") + "</p></aside>");
    lines.push('<section class="sheet">');
    lines.push("<h2>Evidence sheet</h2>");
    lines.push(
      '<p class="meta"><strong>Source:</strong> ' +
        escapeHtml(evidence.source.database + " / " + evidence.source.table) +
        "<br><strong>Generation method:</strong> " +
        escapeHtml(run.method) +
        "<br><strong>Model:</strong> " +
        (run.model_called
          ? escapeHtml(run.model_name) + " (Ollama)"
          : "not called (configured " + escapeHtml(run.model_name) + ")") +
        "<br><strong>Draft origin:</strong> " +
        escapeHtml(run.draft_source) +
        "<br><strong>Snapshot:</strong> " +
        escapeHtml(evidence.snapshot_id) +
        "<br><strong>Generated:</strong> " +
        escapeHtml(evidence.generated_at) +
        "<br><strong>Exported after human approval:</strong> " +
        escapeHtml(exportedAt) +
        "</p>"
    );
    lines.push("<h2 style=\"font-size:1.15rem;margin-top:22px\">Statistics cited in the wording</h2>");
    lines.push("<table><thead><tr><th>Label</th><th>Value</th><th>Definition</th></tr></thead><tbody>");
    result.labels.forEach(function (label) {
      const fact = facts[label];
      lines.push(
        "<tr><td><code>" +
          escapeHtml(fact.label) +
          "</code></td><td>" +
          escapeHtml(fact.display) +
          "</td><td>" +
          escapeHtml(fact.definition) +
          "</td></tr>"
      );
    });
    lines.push("</tbody></table>");
    lines.push('<h2 style="font-size:1.15rem;margin-top:22px">Complete statistic set</h2>');
    lines.push(
      "<table><thead><tr><th>Label</th><th>Column</th><th>Value</th><th>Raw value</th><th>Definition</th></tr></thead><tbody>"
    );
    evidence.statistics.forEach(function (fact) {
      lines.push(
        "<tr><td><code>" +
          escapeHtml(fact.label) +
          "</code></td><td>" +
          escapeHtml(fact.column_name === null ? "—" : fact.column_name) +
          "</td><td class=\"num\">" +
          escapeHtml(fact.display) +
          "</td><td>" +
          escapeHtml(String(fact.value)) +
          "</td><td>" +
          escapeHtml(fact.definition) +
          "</td></tr>"
      );
    });
    lines.push("</tbody></table>");
    lines.push(
      '<p class="foot">Every figure in the commentary above was substituted by the application from a statistic in this snapshot. Wording was edited and approved by a person in the browser before this export. Display values are rounded; raw values are included for audit.</p>'
    );
    lines.push("<details><summary>Machine-readable evidence snapshot</summary><pre>");
    lines.push(escapeHtml(JSON.stringify(evidence, null, 2)));
    lines.push("</pre></details>");
    lines.push("</section></article></main></body></html>");
    return lines.join("\n");
  }

  function download(filename, content, mediaType) {
    const blob = new Blob([content], { type: mediaType + ";charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = filename;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(function () {
      URL.revokeObjectURL(url);
    }, 1200);
  }

  exportButtons.forEach((button) => {
    button.addEventListener("click", function () {
      if (!approved) {
        return;
      }
      const result = validateDraft(collectDraft());
      if (!result.ok) {
        evaluate(true);
        return;
      }
      const exportedAt = new Date().toISOString();
      const base = fileBase();
      const format = button.dataset.export;
      if (format === "json") {
        download(
          base + ".json",
          JSON.stringify(exportObject(result), null, 2),
          "application/json"
        );
      } else if (format === "html") {
        download(base + ".html", buildHtml(result, exportedAt), "text/html");
      } else {
        download(base + ".md", buildMarkdown(result, exportedAt), "text/markdown");
      }
      if (approvalState) {
        approvalState.textContent =
          "Approved. Exported " + format.toUpperCase() + " with its evidence sheet.";
      }
    });
  });

  evaluate(false);
})();
