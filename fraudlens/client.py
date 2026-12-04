"""FraudLens antifraud server SDK — secret key (fk_sk_*) only."""
from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class FrodError(Exception):
    def __init__(self, message: str, *, status: int | None = None, code: str | None = None, body: Any = None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.body = body


class Frod:
    def __init__(
        self,
        api_key: str | None = None,
        *,
        secret_key: str | None = None,
        base_url: str = "https://fraudlens.io",
    ) -> None:
        key = secret_key or api_key
        if not key:
            raise ValueError("secret_key (fk_sk_*) required")
        if key.startswith("fk_pk_"):
            raise ValueError("Publishable keys cannot call the server SDK — use the browser collect SDK")
        self.api_key = key
        self.base_url = base_url.rstrip("/")

    def _req(
        self,
        method: str,
        path: str,
        body: dict | None = None,
        *,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        data = None if body is None else json.dumps(body).encode("utf-8")
        req = urllib.request.Request(
            self.base_url + path,
            data=data,
            method=method,
            headers={
                "X-Api-Key": self.api_key,
                "Accept": "application/json",
                **({"Content-Type": "application/json"} if body is not None else {}),
                **(headers or {}),
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            payload = e.read().decode("utf-8", errors="ignore")
            try:
                parsed: Any = json.loads(payload)
            except json.JSONDecodeError:
                parsed = {"raw": payload}
            err = (parsed or {}).get("error") if isinstance(parsed, dict) else None
            raise FrodError(
                (err or {}).get("message") if isinstance(err, dict) else str(parsed),
                status=e.code,
                code=(err or {}).get("code") if isinstance(err, dict) else None,
                body=parsed,
            ) from e

    def assess(self, *, idempotency_key: str | None = None, **kwargs: Any) -> dict[str, Any]:
        headers = {"Idempotency-Key": idempotency_key} if idempotency_key else None
        return self._req("POST", "/v1/assess", kwargs, headers=headers)

    def email(self, address: str) -> dict[str, Any]:
        return self._req("GET", "/v1/email/" + urllib.parse.quote(address))

    def create_network_session(self, policy: str = "balanced") -> dict[str, Any]:
        return self._req("POST", "/v1/network/sessions", {"policy": policy})

    def network_session(self, session_id: str) -> dict[str, Any]:
        return self._req("GET", "/v1/network/sessions/" + urllib.parse.quote(session_id))

    def decision_policy(self) -> dict[str, Any]:
        return self._req("GET", "/v1/account/decision-policy")

    def set_decision_policy(self, **body: Any) -> dict[str, Any]:
        return self._req("PUT", "/v1/account/decision-policy", body)

    def health(self) -> dict[str, Any]:
        return self._req("GET", "/v1/health")


# Preferred alias
FraudLens = Frod

__all__ = ["Frod", "FraudLens", "FrodError"]
