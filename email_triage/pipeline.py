from __future__ import annotations

from datetime import datetime, timezone

from email_triage.classifier import EmailClassifier
from email_triage.config import Settings
from email_triage.gmail_client import GmailClient
from email_triage.state import StateStore, TriageState


class EmailTriagePipeline:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.state_store = StateStore(settings.state_file)
        self.gmail_client = GmailClient()
        self.classifier = EmailClassifier(api_key=settings.openai_api_key, model=settings.openai_model)

    def run(self) -> list[dict[str, str]]:
        state = self.state_store.load()
        emails = self.gmail_client.fetch_messages_since(self.settings.gmail_user_id, state.last_pulled_at)

        results = []
        for email in emails:
            classification = self.classifier.classify(email)
            results.append(
                {
                    "id": email.id,
                    "subject": email.subject,
                    "sender": email.sender,
                    "date": email.date,
                    "label": classification.label,
                    "reason": classification.reason,
                }
            )

        # Update state only after successful processing.
        self.state_store.save(TriageState(last_pulled_at=datetime.now(tz=timezone.utc)))
        return results
