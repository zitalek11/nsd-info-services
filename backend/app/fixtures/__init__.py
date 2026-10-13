from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any


FIXTURES_DIR = Path(__file__).parent


@lru_cache
def load_fixture(name: str) -> dict[str, Any]:
    path = FIXTURES_DIR / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Fixture not found: {name}")
    return json.loads(path.read_text(encoding="utf-8"))
