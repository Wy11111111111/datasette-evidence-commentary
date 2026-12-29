# Integrating Ollama into the plugin

This is the code path the placement brief asks the team to explore: calling
Ollama from an application rather than only chatting in its UI.

## Local setup

1. Install Ollama from <https://ollama.com/download> and make sure it is running
   (`ollama serve`, or the desktop app).
2. Pull an installed model, for example `ollama pull qwen2.5:7b`.
3. Check it is available with `ollama list`.
4. The plugin defaults to `http://127.0.0.1:11434/api/chat` and
   `qwen2.5:7b`. Change the model in Datasette metadata if the team uses another
   installed name.
5. Open the evidence page and press **Generate draft with Ollama**. There is no
   automatic call on page load.

The official API reference is <https://docs.ollama.com/api/chat>. The project
uses the non-streaming chat shape:

```json
{
  "model": "qwen2.5:7b",
  "messages": [
    {"role": "system", "content": "…rules…"},
    {"role": "user", "content": "…example…"},
    {"role": "assistant", "content": "…example answer…"},
    {"role": "user", "content": "…bounded statistics…"}
  ],
  "stream": false,
  "format": {"type": "object", "properties": {}, "required": []},
  "options": {"temperature": 0, "num_predict": 700}
}
```

`format` is actually the explicit JSON schema in `model._response_schema()`:
an object with exactly `headline`, `paragraphs`, and `caveats`; the former is a
string and the others are arrays of strings. Ollama 0.5.7's structured output
was exercised locally. The application still validates the object again; schema
support is not used as the safety boundary.

## Qwen 3.5 4B option (tested)

`qwen3.5:4b` is a newer 4.2B tag whose metadata declares `requires 0.30.0` and
thinking support. The old Ollama 0.5.7 installed on this machine returned HTTP
412 while pulling it; a portable Ollama 0.40.24 was used for the test. The tag
is 3.3 GB (Q4_K_M) and the download required a model store writable by that
process. In this proxy environment the registry CDN resolved to a fake-IP
address, so the local `ollama pull --insecure qwen3.5:4b` workaround was needed;
that flag was for this local pull only and is not set on the plugin's request
path.

Recommended Datasette metadata:

```json
{
  "plugins": {
    "datasette-evidence-commentary": {
      "model_endpoint": "http://127.0.0.1:11434/api/chat",
      "model_name": "qwen3.5:4b",
      "allowed_model_hosts": ["127.0.0.1", "localhost", "::1"],
      "think": false,
      "max_paragraphs": 16,
      "timeout_seconds": 60
    }
  }
}
```

`think` is optional: `null`/omitted leaves the model/runtime default untouched;
`true` or `false` sends Ollama's thinking control. For Qwen 3.5 the default is
thinking on; in a 180 s probe with default thinking the model had not returned
an accepted draft, whereas `think:false` returned a validated draft in 4.58 s.
`max_paragraphs` bounds the draft and system prompt; Qwen 3.5 commonly uses more
paragraphs than Qwen2.5. A sixteen-paragraph allowance is needed for the
eight-column demo and wide-table fixture. The final evaluated Qwen3.5 run
accepted 19 of 19 non-empty cases, mean 4.57 s, and the baseline still won 6 of
20 pairwise judgments.
See `evaluation/results/qwen3.5-4b/`.

## What the application sends

- System instructions and a short synthetic example in which every figure is a
  placeholder.
- `language`, `truncated`, sanitised `column_names`, and the evidence statistics.
- Each statistic object is `{label, value, definition}` where `value` is a
  **placeholder handle** such as `[c04.mean]`, not the figure. Raw preview rows
  are never part of the messages.
- The request is serialised and checked against `max_request_bytes`.
- Statistics are added only while both message character count and serialized
  request bytes stay within limits. Labels that did not fit are not in the
  validation allow-list.

## What comes back and how it is treated

`OllamaClient.generate` reads the HTTP response in chunks, stops above
`max_response_bytes`, rejects non-200 and redirects, and validates the envelope
with duplicate-key detection. It requires `done: true` and a string
`message.content`. That content is untrusted JSON, so `validate_draft` checks:

- raw JSON object, no code fence;
- exactly the three top-level keys, no duplicates, no extra keys;
- string types, paragraph/caveat counts and per-field character limits;
- only labels in the exact allow-list; the model's `[label]` syntax is
  normalised to the editor's `{{label}}`;
- no literal Unicode numeric characters, malformed braces, HTML-like angle
  brackets, or invisible control characters;
- at least one cited statistic.

If anything fails, the response page says **“No model draft was shown.”** and
leaves the evidence on screen for a retry or the deterministic baseline.
Rejected content is never rendered. `tests/test_model.py` mocks the transport; a
real local generation was also run on 19 December 2026.

## Safety configuration

`model_endpoint` is admin metadata only. The default allow-list is loopback.
To use an institution-approved remote Ollama-compatible endpoint, configure
both:

```json
{
  "plugins": {
    "datasette-evidence-commentary": {
      "model_endpoint": "https://approved.example.ac.uk/api/chat",
      "allowed_model_hosts": ["approved.example.ac.uk"],
      "model_name": "the-approved-model-tag",
      "timeout_seconds": 120
    }
  }
}
```

Remote URLs require HTTPS. Credentials in the URL, query fragments and
non-`/api/chat` paths are refused. HTTP redirects are not followed. Proxies from
environment variables are ignored. The plugin does not implement an API key;
use an approved gateway if one is required. Do not put a token in the URL or
metadata. Confirm with the supervisor that the endpoint/model is approved before
using it on real data.

## Qwen2.5 7B local test observation (first run)

- Installed Ollama 0.5.7, `qwen2.5:7b`, RTX 4060 Laptop GPU.
- With raw numeric values in the prompt, the small model repeatedly copied or
  invented figures and was rejected. That motivated sending only placeholder
  handles.
- With placeholder handles, schema-enforced keys, square-bracket examples and
  the normalisation described above, the demo table (the then-default `25` of
  `36` rows) returned
  an accepted editable draft in about six seconds. The evaluation run then
  produced 14 accepted, 5 rejected and 1 skipped-empty result out of 20.
- One regex-pattern JSON schema experiment crashed the installed Ollama
  `schema_to_grammar`; the project does not send regex patterns. It uses only
  the simple object/array/string schema above. Restarting `ollama serve` recovered
  the daemon. Record exact Ollama version in future reports.

The model's prose can still be wrong or unsupported despite valid placeholders.
Never bypass review; read [evaluation/REPORT.md](../evaluation/REPORT.md).
