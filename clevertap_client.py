"""HTTP client for CleverTap real-time users (now.json) and user profiles (profile.json)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

import httpx

import time

REQUEST_TIMEOUT = 60.0
PARTIAL_POLL_INTERVAL = 2.0
PARTIAL_POLL_MAX_ATTEMPTS = 5


@dataclass(frozen=True)
class CleverTapConfig:
    base_url: str
    account_id: str
    passcode: str


_CONFIG = CleverTapConfig(
    base_url="https://eu1.api.clevertap.com",
    account_id="ADD_YOUR_ACCOUNT_ID_HERE",
    passcode="ADD_YOUR_PASSCODE_HERE",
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


def get_event_trends_last_15_days(
    event_name: str,
    trend_type: str = "daily",
    sum_event_prop: str | None = None,
    unique: bool = False,
) -> dict[str, Any]:
    """Fetch CleverTap trends for a single event over the trailing 15-day window.

    Behavior:
      1. Builds a POST to /1/counts/trends.json with:
         - event_name: the event to analyze
         - from/to:    YYYYMMDD ints spanning today-14 through today (inclusive, 15 days)
         - unique:     False -> raw event counts; True -> distinct profile counts
         - groups:     a single group {"trend": {"trend_type": trend_type}}
         - sum_event_prop (optional): name of an integer event property to sum per
           bucket instead of counting (e.g. "Amount" on a Charged event for revenue).
      2. If CleverTap answers with {"status": "partial", "req_id": <int>}, the query
         is still being computed server-side. This function transparently polls
         GET /1/counts/trends.json?req_id=<id> every PARTIAL_POLL_INTERVAL seconds
         up to PARTIAL_POLL_MAX_ATTEMPTS times, returning the first non-partial
         payload. If the limit is reached while still partial, the last partial
         response is returned so the caller can decide to retry.

    Args:
      event_name: Exact event name as recorded in CleverTap.
      trend_type: "daily" | "weekly" | "monthly" granularity for the single group.
      sum_event_prop: Optional integer event property name to aggregate via SUM.
      unique: If True, returns unique profile counts instead of event counts.

    Returns:
      Parsed JSON dict from CleverTap. On success, the "trend" group maps bucket
      keys (YYYYMMDD for daily, YYYYWW for weekly, YYYYMM for monthly) to numeric
      values. May still contain {"status": "partial", ...} only if polling was
      exhausted.

    Raises:
      httpx.HTTPStatusError: for non-2xx responses from CleverTap on any call.
    """
    config = _CONFIG
    url = f"{config.base_url.rstrip('/')}/1/counts/trends.json"

    today = date.today()
    start = today - timedelta(days=14)
    payload: dict[str, Any] = {
        "event_name": event_name,
        "from": int(start.strftime("%Y%m%d")),
        "to": int(today.strftime("%Y%m%d")),
        "unique": unique,
        "groups": {"trend": {"trend_type": trend_type}},
    }
    if sum_event_prop:
        payload["sum_event_prop"] = sum_event_prop

    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        response = client.post(url, json=payload, headers=_headers(config))
        response.raise_for_status()
        data = response.json()

        attempts = 0
        while data.get("status") == "partial" and "req_id" in data:
            if attempts >= PARTIAL_POLL_MAX_ATTEMPTS:
                return data
            time.sleep(PARTIAL_POLL_INTERVAL)
            poll = client.get(
                url,
                params={"req_id": data["req_id"]},
                headers=_headers(config),
            )
            poll.raise_for_status()
            data = poll.json()
            attempts += 1
        return data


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
