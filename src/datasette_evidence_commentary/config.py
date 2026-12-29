"""Plugin configuration with bounds that are easy to audit."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping
from urllib.parse import urlsplit


PLUGIN_NAME = "datasette-evidence-commentary"
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


class ConfigurationError(Exception):
    code = "invalid_configuration"

    def __init__(self, message: str):
        super().__init__(message)
        self.public_message = message


@dataclass(frozen=True)
class Settings:
    model_endpoint: str = "http://127.0.0.1:11434/api/chat"
    model_name: str = "qwen2.5:7b"
    allowed_model_hosts: tuple[str, ...] = tuple(sorted(LOOPBACK_HOSTS))
    language: str = "English"
    default_limit: int = 50
    max_limit: int = 500
    max_import_bytes: int = 2_000_000
    max_import_rows: int = 5_000
    max_import_columns: int = 100
    import_dir: str = ".datasette-evidence-imports"
    max_cell_chars: int = 160
    max_prompt_chars: int = 12000
    max_request_bytes: int = 65536
    max_response_bytes: int = 32768
    timeout_seconds: float = 60.0
    num_predict: int = 700
    # None leaves Ollama's model default untouched.  Set False for thinking
    # models such as Qwen 3.5 when deterministic JSON output is wanted quickly.
    think: bool | None = None
    max_headline_chars: int = 160
    max_paragraph_chars: int = 420
    max_paragraphs: int = 5
    max_caveats: int = 2
    max_caveat_chars: int = 300
    max_read_seconds: float = 3.0

    @classmethod
    def from_datasette(cls, datasette: Any) -> "Settings":
        raw = datasette.plugin_config(PLUGIN_NAME) or {}
        return cls.from_mapping(raw)

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "Settings":
        if not isinstance(raw, Mapping):
            raise ConfigurationError("Plugin configuration must be a JSON object")
        known = set(cls.__dataclass_fields__)
        unknown = sorted(set(raw) - known)
        if unknown:
            raise ConfigurationError(
                "Unknown plugin configuration key(s): " + ", ".join(unknown)
            )
        defaults = cls()
        values: dict[str, Any] = {}
        for name in known:
            value = raw.get(name, getattr(defaults, name))
            if name == "model_endpoint":
                if not isinstance(value, str) or not value.strip():
                    raise ConfigurationError("model_endpoint must be a non-empty string")
                values[name] = value.strip()
            elif name == "model_name":
                if not isinstance(value, str) or not value.strip() or len(value) > 120:
                    raise ConfigurationError("model_name must be a short non-empty string")
                values[name] = value.strip()
            elif name == "allowed_model_hosts":
                if isinstance(value, str):
                    items = [piece.strip() for piece in value.split(",")]
                elif isinstance(value, (list, tuple)):
                    items = [str(piece).strip() for piece in value]
                else:
                    raise ConfigurationError("allowed_model_hosts must be a list of hostnames")
                clean = tuple(sorted({item.lower() for item in items if item}))
                if not clean:
                    raise ConfigurationError("allowed_model_hosts cannot be empty")
                values[name] = clean
            elif name == "language":
                if not isinstance(value, str) or not value.strip() or len(value) > 60:
                    raise ConfigurationError("language must be a short non-empty string")
                values[name] = value.strip()
            elif name == "import_dir":
                if (
                    not isinstance(value, str)
                    or not value.strip()
                    or len(value) > 500
                    or "\x00" in value
                ):
                    raise ConfigurationError(
                        "import_dir must be a short non-empty directory path"
                    )
                values[name] = value.strip()
            elif name == "think":
                if value is not None and not isinstance(value, bool):
                    raise ConfigurationError("think must be true, false, or null")
                values[name] = value
            elif name in {"timeout_seconds", "max_read_seconds"}:
                number = _number(name, value)
                high = 300.0 if name == "timeout_seconds" else 30.0
                if not 0.1 <= number <= high:
                    raise ConfigurationError(f"{name} must be between 0.1 and {high}")
                values[name] = number
            else:
                values[name] = _integer(name, value)

        result = cls(**values)
        if result.max_limit < 1 or result.max_limit > 2000:
            raise ConfigurationError("max_limit must be between 1 and 2000")
        if not 1 <= result.default_limit <= result.max_limit:
            raise ConfigurationError("default_limit must be between 1 and max_limit")
        for name, low, high in (
            ("max_cell_chars", 20, 1000),
            ("max_prompt_chars", 1500, 60000),
            ("max_request_bytes", 4096, 262144),
            ("max_response_bytes", 1024, 262144),
            ("num_predict", 64, 2048),
            ("max_headline_chars", 24, 500),
            ("max_paragraph_chars", 60, 2000),
            ("max_paragraphs", 1, 32),
            ("max_caveats", 0, 6),
            ("max_caveat_chars", 60, 1200),
            ("max_import_bytes", 1_000, 10_000_000),
            ("max_import_rows", 1, 100_000),
            ("max_import_columns", 1, 500),
        ):
            number = getattr(result, name)
            if not low <= number <= high:
                raise ConfigurationError(f"{name} must be between {low} and {high}")
        if result.max_prompt_chars > result.max_request_bytes:
            raise ConfigurationError("max_prompt_chars must not exceed max_request_bytes")
        validate_endpoint(result.model_endpoint, result.allowed_model_hosts)
        return result


def _integer(name: str, value: Any) -> int:
    if isinstance(value, bool):
        raise ConfigurationError(f"{name} must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().isascii() and value.strip().isdigit():
        return int(value.strip())
    raise ConfigurationError(f"{name} must be an integer")


def _number(name: str, value: Any) -> float:
    if isinstance(value, bool):
        raise ConfigurationError(f"{name} must be a number")
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value))
    except (TypeError, ValueError) as ex:
        raise ConfigurationError(f"{name} must be a number") from ex


def validate_endpoint(endpoint: str, allowed_hosts: tuple[str, ...]) -> None:
    """Only talk to an explicitly approved host, over HTTPS unless loopback."""

    parsed = urlsplit(endpoint)
    if parsed.scheme not in {"http", "https"}:
        raise ConfigurationError("model_endpoint must use http or https")
    if parsed.username or parsed.password:
        raise ConfigurationError("model_endpoint must not contain credentials")
    if parsed.query or parsed.fragment:
        raise ConfigurationError("model_endpoint must not contain a query string or fragment")
    hostname = (parsed.hostname or "").lower()
    if not hostname or hostname not in allowed_hosts:
        raise ConfigurationError(
            "model_endpoint host is not listed in allowed_model_hosts"
        )
    if parsed.scheme == "http" and hostname not in LOOPBACK_HOSTS:
        raise ConfigurationError("Remote model endpoints must use HTTPS")
    if not parsed.path.rstrip("/").endswith("/api/chat"):
        raise ConfigurationError("model_endpoint must be an Ollama /api/chat endpoint")
