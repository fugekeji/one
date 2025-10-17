"""Example script that submits a code snippet to the cto.new API.

Usage:
    export CTO_NEW_API_KEY="your-api-key"
    python examples/run_code_sample.py

Optional environment variables:
    CTO_NEW_API_URL - Override the API base URL (defaults to https://api.cto.new/v1)
    CTO_NEW_TIMEOUT  - Customize the HTTP timeout in seconds
"""

from __future__ import annotations

import os
import time
from typing import Any, Dict

from cto_new import CTOClient, CTOClientError


def _render_table(data: Dict[str, Any]) -> str:
    if not data:
        return "Result: <empty>"

    width = max(len(key) for key in data) + 2
    lines = ["Result:"]
    for key, value in data.items():
        lines.append(f"  {key.ljust(width)}{value}")
    return "\n".join(lines)


def main() -> None:
    client = CTOClient.from_env()

    # Developers can customise the snippet below to match their use-case.
    code = os.environ.get(
        "CTO_NEW_SAMPLE_CODE",
        "print('Hello from cto.new!')\nresult = 2 + 2\nprint('2 + 2 =', result)",
    )

    try:
        submission = client.submit_code_sample(language="python", code=code)
    except CTOClientError as exc:  # pragma: no cover - illustrative sample
        raise SystemExit(f"Failed to submit code sample: {exc}")

    execution_id = submission.get("id")
    if not execution_id:
        raise SystemExit(
            "The cto.new API response did not contain an execution id. "
            "Check that your API key is valid and the endpoint is correct."
        )

    print("Submitted sample. Execution ID:", execution_id)

    # Simple polling loop for demo purposes only. In production you may want a
    # webhook callback or exponential backoff.
    for attempt in range(1, 6):
        print(f"Polling attempt {attempt}...")
        try:
            execution = client.fetch_code_sample(execution_id)
        except CTOClientError as exc:  # pragma: no cover - illustrative sample
            raise SystemExit(f"Failed to poll execution: {exc}")

        status = execution.get("status", "unknown")
        if status in {"succeeded", "completed"}:
            print("Execution completed successfully!\n")
            print(_render_table(execution))
            break
        if status in {"failed", "errored"}:
            raise SystemExit(f"Execution failed: {execution.get('error')}")

        time.sleep(2)
    else:
        raise SystemExit("Timed out waiting for cto.new execution to finish.")


if __name__ == "__main__":
    main()
