from __future__ import annotations

import json

from email_triage.config import Settings
from email_triage.pipeline import EmailTriagePipeline


def main() -> None:
    settings = Settings.from_env()
    pipeline = EmailTriagePipeline(settings)
    results = pipeline.run()
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
