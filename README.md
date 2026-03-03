# Gmail Critical Email Triage (Python)

This project pulls emails from Gmail **incrementally** (from the last successful pull time to now), classifies each message as `critical` or `not-critical` with OpenAI, and stores state so the next run resumes where it left off.

## What it does
- Pulls Gmail messages using the Gmail API.
- Uses a persistent state file (`state/triage_state.json` by default) containing `last_pulled_at`.
- Sends each email to an OpenAI model for classification.
- Prints JSON output with label + reasoning.

## Setup
1. Create and activate a Python virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create Google OAuth credentials for Gmail API and download `credentials.json` into the project root.
4. Set environment variables:
   ```bash
   export OPENAI_API_KEY="your_api_key"
   export OPENAI_MODEL="gpt-4.1-mini"   # optional
   export GMAIL_USER_ID="me"            # optional
   export STATE_FILE="state/triage_state.json"  # optional
   ```

## Run
```bash
python main.py
```

First run will open browser auth for Gmail and create `token.json`. Next runs refresh token and continue from the stored `last_pulled_at`.

## Notes
- The script updates `last_pulled_at` **only after** it finishes classifying all fetched emails.
- If you need durability for very large inboxes, persist per-message IDs in a DB and checkpoint in smaller batches.
