from __future__ import annotations

import base64
from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
from typing import Any

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.auth.transport.requests import Request

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


@dataclass
class EmailMessage:
    id: str
    thread_id: str
    subject: str
    sender: str
    date: str
    snippet: str
    body: str


class GmailClient:
    def __init__(self, credentials_path: str = "credentials.json", token_path: str = "token.json") -> None:
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = self._build_service()

    def _build_service(self):
        creds = None
        try:
            creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)
        except FileNotFoundError:
            pass

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
                creds = flow.run_local_server(port=0)
            with open(self.token_path, "w", encoding="utf-8") as token:
                token.write(creds.to_json())

        return build("gmail", "v1", credentials=creds)

    def fetch_messages_since(self, user_id: str, from_dt: datetime) -> list[EmailMessage]:
        query = f"after:{int(from_dt.timestamp())}"
        messages: list[EmailMessage] = []
        page_token = None

        try:
            while True:
                response = (
                    self.service.users()
                    .messages()
                    .list(userId=user_id, q=query, pageToken=page_token)
                    .execute()
                )

                for item in response.get("messages", []):
                    raw_msg = (
                        self.service.users()
                        .messages()
                        .get(userId=user_id, id=item["id"], format="full")
                        .execute()
                    )
                    messages.append(self._to_email_message(raw_msg))

                page_token = response.get("nextPageToken")
                if not page_token:
                    break
        except HttpError as exc:
            raise RuntimeError(f"Error pulling Gmail messages: {exc}") from exc

        return messages

    def _to_email_message(self, raw_msg: dict[str, Any]) -> EmailMessage:
        headers = {h["name"].lower(): h["value"] for h in raw_msg["payload"].get("headers", [])}
        body = self._extract_body(raw_msg.get("payload", {}))
        parsed_date = headers.get("date", "")
        try:
            parsed_date = parsedate_to_datetime(parsed_date).isoformat()
        except Exception:
            pass
        return EmailMessage(
            id=raw_msg["id"],
            thread_id=raw_msg.get("threadId", ""),
            subject=headers.get("subject", "(no subject)"),
            sender=headers.get("from", "unknown"),
            date=parsed_date,
            snippet=raw_msg.get("snippet", ""),
            body=body,
        )

    def _extract_body(self, payload: dict[str, Any]) -> str:
        if payload.get("body", {}).get("data"):
            return self._decode_body(payload["body"]["data"])

        for part in payload.get("parts", []) or []:
            mime = part.get("mimeType", "")
            if mime in {"text/plain", "text/html"} and part.get("body", {}).get("data"):
                return self._decode_body(part["body"]["data"])

        return ""

    @staticmethod
    def _decode_body(data: str) -> str:
        decoded = base64.urlsafe_b64decode(data.encode("UTF-8"))
        return decoded.decode("utf-8", errors="replace")
