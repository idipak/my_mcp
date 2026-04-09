"""HTTP client for CleverTap real-time users (now.json) and user profiles (profile.json)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

REQUEST_TIMEOUT = 60.0


@dataclass(frozen=True)
class CleverTapConfig:
    base_url: str
    account_id: str
    passcode: str


_CONFIG = CleverTapConfig(
    base_url="https://eu1.api.clevertap.com",
    account_id="658-K78-4W7Z",
    passcode="WTE-RMW-ASEL",
)


def _headers(config: CleverTapConfig) -> dict[str, str]:
    return {
        "X-CleverTap-Account-Id": config.account_id,
        "X-CleverTap-Passcode": config.passcode,
        "Content-Type": "application/json",
    }


def get_realtime_active_users_now() -> dict[str, Any]:
    """POST to CleverTap now.json (active users in the last five minutes)."""
    config = _CONFIG
    url = f"{config.base_url.rstrip('/')}/1/now.json"
    payload = {"user_type": True}

    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        response = client.post(url, json=payload, headers=_headers(config))
        response.raise_for_status()
        return response.json()


def get_user_profile_by_identity(identity: str) -> dict[str, Any]:
    """GET CleverTap profile.json for a user by identity (profileData and events)."""
    config = _CONFIG
    url = f"{config.base_url.rstrip('/')}/1/profile.json"

    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        response = client.get(
            url,
            params={"identity": str(identity)},
            headers=_headers(config),
        )
        response.raise_for_status()
        return response.json()
