from __future__ import annotations

import re
from typing import Any


_SECRET_KEYS = re.compile(
    r"(password|passwd|secret|api[_-]?key|access[_-]?token|refresh[_-]?token|authorization|bearer)",
    re.I,
)


def mask_secrets(value: Any) -> Any:
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if _SECRET_KEYS.search(str(k)):
                out[k] = "***"
            else:
                out[k] = mask_secrets(v)
        return out
    if isinstance(value, list):
        return [mask_secrets(v) for v in value]
    if isinstance(value, str) and len(value) > 40 and re.fullmatch(r"[A-Za-z0-9_\-\.=]+", value):
        # heuristic: long opaque tokens
        return value[:4] + "***"
    return value


def assert_no_secrets_in_payload(payload: dict[str, Any]) -> None:
    flat = str(mask_secrets(payload))
    # After masking, raw secret-looking keys should not remain unmasked in keys
    assert "***" in flat or "password" not in flat.lower()
