"""HTTP client for Multiply estimator user-view API."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

REQUEST_TIMEOUT = 60.0


@dataclass(frozen=True)
class MultiplyConfig:
    base_url: str
    bearer_token: str
    org_id: int
    user_id: int
    user_name: str


_CONFIG = MultiplyConfig(
    base_url="https://dev.letsmultiply.co",
    bearer_token=("ADD_YOUR_BEARER_TOKEN_HERE"),
    org_id=1340,
    user_id=459,
    user_name="9999112422",
)


def _headers(config: MultiplyConfig, org_id: int, user_id: int) -> dict[str, str]:
    return {
        "user-agent": "Dart/3.10 (dart:io)",
        "x-user-role": "CONTRACTOR",
        "accept-encoding": "gzip",
        "x-user-name": config.user_name,
        "authorization": f"Bearer {config.bearer_token}",
        "x-payment-mode": "WEBPAGE",
        "content-type": "application/json",
        "x-service-type": "PROCUREMENT",
        "x-payment-client": "JUSPAY",
        "x-org-id": str(org_id),
        "accept-language": "en",
        "x-channel": "CONTRACTOR_APP",
        "x-user-id": str(user_id),
        "x-language": "En",
        "accept-version": "v1",
    }


def search_estimator_user_view(
    client_name: str,
    *,
    page_size: int = 10,
    offset: int = 0,
) -> dict[str, Any]:
    """POST to Multiply app estimator/quotation user-view (client search in estimator context)."""
    config = _CONFIG
    resolved_org = config.org_id
    resolved_user = config.user_id

    url = (
        f"{config.base_url}/v4/api/org/{resolved_org}/user/{resolved_user}"
        "/estimator/user-view"
    )
    payload = {
        "pageSize": page_size,
        "offset": offset,
        "userId": resolved_user,
        "orgId": resolved_org,
        "clientName": client_name,
    }

    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        response = client.post(
            url,
            json=payload,
            headers=_headers(config, resolved_org, resolved_user),
        )
        response.raise_for_status()
        return response.json()


def fetch_estimate_details(estimate_id: int) -> dict[str, Any]:
    """GET Multiply app estimate/quotation details by id (same ids as in estimator user-view search results)."""
    config = _CONFIG
    resolved_org = config.org_id
    resolved_user = config.user_id

    url = f"{config.base_url}/v2/api/estimate/fetch/{estimate_id}"
    headers = {
        **_headers(config, resolved_org, resolved_user),
        "x-estimator-version": "V4",
    }

    with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
        response = client.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
