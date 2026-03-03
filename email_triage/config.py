from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    openai_api_key: str
    openai_model: str = "gpt-4.1-mini"
    gmail_user_id: str = "me"
    state_file: Path = Path("state/triage_state.json")


    @staticmethod
    def from_env() -> "Settings":
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")

        model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
        user_id = os.getenv("GMAIL_USER_ID", "me")
        state_file = Path(os.getenv("STATE_FILE", "state/triage_state.json"))
        return Settings(
            openai_api_key=api_key,
            openai_model=model,
            gmail_user_id=user_id,
            state_file=state_file,
        )
