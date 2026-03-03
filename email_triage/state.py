from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class TriageState:
    """State persisted between runs."""

    last_pulled_at: datetime


class StateStore:
    """Simple JSON-backed state store for incremental pulling."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> TriageState:
        if not self.path.exists():
            # Default to Unix epoch on first run to fetch everything.
            return TriageState(last_pulled_at=datetime.fromtimestamp(0, tz=timezone.utc))

        raw = json.loads(self.path.read_text())
        return TriageState(last_pulled_at=datetime.fromisoformat(raw["last_pulled_at"]))

    def save(self, state: TriageState) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {"last_pulled_at": state.last_pulled_at.astimezone(timezone.utc).isoformat()}
        self.path.write_text(json.dumps(payload, indent=2))
