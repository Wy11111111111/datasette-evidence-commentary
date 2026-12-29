(function () {
  "use strict";

  const forms = Array.from(
    document.querySelectorAll("form[data-generation-form]")
  );
  if (!forms.length) {
    return;
  }

  let active = false;

  function pad(value) {
    return String(value).padStart(2, "0");
  }

  function elapsedText(milliseconds) {
    const totalSeconds = Math.max(0, Math.floor(milliseconds / 1000));
    const hours = Math.floor(totalSeconds / 3600);
    const minutes = Math.floor((totalSeconds % 3600) / 60);
    const seconds = totalSeconds % 60;
    if (hours > 0) {
      return hours + ":" + pad(minutes) + ":" + pad(seconds);
    }
    return minutes + ":" + pad(seconds);
  }

  const overlay = document.getElementById("generation-progress");
  const title = document.getElementById("generation-title");
  const message = document.getElementById("generation-message");
  const kicker = document.getElementById("generation-kicker");
  const elapsed = document.getElementById("generation-elapsed");

  forms.forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (active) {
        event.preventDefault();
        return;
      }
      active = true;
      const submitter = event.submitter;
      const mode =
        submitter && submitter.name === "mode" ? submitter.value : "model";
      if (submitter && submitter.name === "mode") {
        // A disabled submit button is not included in the posted form data,
        // so preserve its mode in a hidden field before disabling the buttons.
        const hidden = document.createElement("input");
        hidden.type = "hidden";
        hidden.name = "mode";
        hidden.value = submitter.value;
        form.appendChild(hidden);
      }
      const isTemplate = mode === "baseline";
      if (overlay) {
        overlay.hidden = false;
      }
      if (kicker) {
        kicker.textContent = isTemplate
          ? "Template in progress"
          : "Model request in progress";
      }
      if (title) {
        title.textContent = isTemplate
          ? "Building statistics-only wording…"
          : "Waiting for Ollama…";
      }
      if (message) {
        message.textContent = isTemplate
          ? "This uses fixed templates and does not call a model. It should finish quickly."
          : "Local generation can take several minutes (sometimes three or four). Keep this tab open; the page will update when the draft is ready.";
      }
      form.setAttribute("aria-busy", "true");
      if (elapsed) {
        elapsed.textContent = "0:00";
      }
      const startedAt = Date.now();
      const timer = window.setInterval(function () {
        if (elapsed) {
          elapsed.textContent = elapsedText(Date.now() - startedAt);
        }
      }, 250);
      window.setTimeout(function () {
        form.querySelectorAll('button[type="submit"]').forEach(function (button) {
          button.disabled = true;
        });
      }, 0);
      window.addEventListener("pagehide", function () {
        window.clearInterval(timer);
      });
    });
  });
})();
