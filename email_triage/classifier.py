from __future__ import annotations

import json
from dataclasses import dataclass

from openai import OpenAI

from email_triage.gmail_client import EmailMessage


@dataclass
class ClassificationResult:
    label: str
    reason: str


class EmailClassifier:
    def __init__(self, api_key: str, model: str) -> None:
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def classify(self, email: EmailMessage) -> ClassificationResult:
        prompt = {
            "subject": email.subject,
            "from": email.sender,
            "date": email.date,
            "snippet": email.snippet,
            "body": email.body[:4000],
        }

        response = self.client.responses.create(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": (
                        "Classify an email as critical or not-critical. "
                        "Critical means urgent action, high business impact, security alerts, "
                        "financial deadlines, or messages from important stakeholders that need quick response. "
                        "Return strict JSON with keys: label (critical|not-critical), reason."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(prompt),
                },
            ],
            text={"format": {"type": "json_object"}},
        )

        parsed = json.loads(response.output_text)
        label = parsed.get("label", "not-critical")
        reason = parsed.get("reason", "")
        if label not in {"critical", "not-critical"}:
            label = "not-critical"
        return ClassificationResult(label=label, reason=reason)
