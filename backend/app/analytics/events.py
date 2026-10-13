from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from ..models.common import AnalyticsEvent
from ..settings import Settings


class AnalyticsSink:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._lock = Lock()

    def track(self, event: AnalyticsEvent) -> None:
        if not self.settings.analytics_enabled:
            return
        payload = event.model_dump()
        payload["ts"] = (event.ts or datetime.now(timezone.utc)).isoformat()
        path = Path(self.settings.analytics_log_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(payload, ensure_ascii=False)
        with self._lock:
            with path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")
