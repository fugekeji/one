"""Lightweight HTTP client for the cto.new public API.

This module provides a tiny convenience wrapper around ``requests`` to make it
simpler to interact with the cto.new API from Python applications or scripts.
The goal is to offer a drop-in, well-documented example that developers can
borrow for their own integrations.

The client is intentionally small in scope: it demonstrates how to

* authenticate using a personal API key,
* submit a code execution request, and
* poll for execution results.

Adjust the endpoint names to match the latest public API surface of cto.new if
it changes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Optional
import os

import requests
from requests import Response


class CTOClientError(RuntimeError):
    """Raised when the cto.new API returns an error response."""


@dataclass(slots=True)
class CTOClientConfig:
    """Configuration container for :class:`CTOClient`.

    Attributes
    ----------
    api_key:
        Personal access token generated from the cto.new dashboard.
    base_url:
        Base URL for the API. Defaults to the public cloud endpoint.
    timeout:
        Socket timeout (in seconds) applied to HTTP requests.
    default_metadata:
        Optional metadata that will be merged into every submission payload.
    session:
        Optional pre-configured :class:`requests.Session`.
    """

    api_key: str
    base_url: str = "https://api.cto.new/v1"
    timeout: int = 30
    default_metadata: Dict[str, Any] = field(default_factory=dict)
    session: Optional[requests.Session] = None


class CTOClient:
    """Minimal client for the cto.new API."""

    def __init__(self, config: CTOClientConfig) -> None:
        if not config.api_key:
            raise ValueError("An API key is required to authenticate with cto.new")

        self._base_url = config.base_url.rstrip("/")
        self._api_key = config.api_key
        self._timeout = config.timeout
        self._default_metadata = dict(config.default_metadata)
        self._session = config.session or requests.Session()

    @classmethod
    def from_env(cls) -> "CTOClient":
        """Build a client using ``CTO_NEW_API_KEY`` and optional ``CTO_NEW_API_URL`` env vars."""

        api_key = os.getenv("CTO_NEW_API_KEY", "").strip()
        base_url = os.getenv("CTO_NEW_API_URL", "https://api.cto.new/v1").strip()
        timeout_raw = os.getenv("CTO_NEW_TIMEOUT", "").strip()

        timeout = int(timeout_raw) if timeout_raw else 30

        config = CTOClientConfig(api_key=api_key, base_url=base_url, timeout=timeout)
        return cls(config)

    # ------------------------------------------------------------------
    # Public API methods
    # ------------------------------------------------------------------
    def submit_code_sample(
        self,
        *,
        language: str,
        code: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Submit a code sample for execution.

        Parameters
        ----------
        language:
            Which runtime to execute the code under (``"python"``, ``"node"`` etc.).
        code:
            The source code to execute.
        metadata:
            Optional structured metadata forwarded to the cto.new API.

        Returns
        -------
        dict
            The JSON document returned by the API, typically containing an
            ``id`` field that can be used to poll for status updates.
        """

        payload = {
            "language": language,
            "code": code,
            "metadata": {**self._default_metadata, **(metadata or {})},
        }

        response = self._session.post(
            f"{self._base_url}/code-samples",
            json=payload,
            headers=self._headers(),
            timeout=self._timeout,
        )
        return self._handle_response(response)

    def fetch_code_sample(self, execution_id: str) -> Dict[str, Any]:
        """Fetch an execution by its identifier returned from :meth:`submit_code_sample`."""

        response = self._session.get(
            f"{self._base_url}/code-samples/{execution_id}",
            headers=self._headers(),
            timeout=self._timeout,
        )
        return self._handle_response(response)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "cto.new-code-sample-client/1.0",
        }

    def _handle_response(self, response: Response) -> Dict[str, Any]:
        try:
            response.raise_for_status()
        except requests.HTTPError as exc:  # pragma: no cover - illustrative sample
            message = self._extract_error_message(response)
            raise CTOClientError(message) from exc

        try:
            return response.json()
        except ValueError as exc:  # pragma: no cover - illustrative sample
            raise CTOClientError("cto.new API returned a non-JSON response") from exc

    @staticmethod
    def _extract_error_message(response: Response) -> str:
        try:
            payload = response.json()
        except ValueError:
            return response.text or f"HTTP {response.status_code}"

        if isinstance(payload, dict):
            for key in ("error", "message", "detail"):
                if key in payload:
                    return str(payload[key])

        return str(payload)


__all__ = ["CTOClient", "CTOClientConfig", "CTOClientError"]
