"""
FastMCP quickstart example.

Run from the repository root:
    uv run examples/snippets/servers/fastmcp_quickstart.py
"""

from typing import Any

from mcp.server.fastmcp import FastMCP

from clevertap_client import (
    get_event_trends_last_15_days,
    get_realtime_active_users_now,
    get_user_profile_by_identity,
)
from multiply_client import fetch_estimate_details, search_estimator_user_view

# Create an MCP server
mcp = FastMCP("Demo", json_response=True)


@mcp.tool()
def search_multiply_client_quotations(search_term: str) -> dict[str, Any]:
    """Search user on Multiply app estimator/quotation user-view."""
    return search_estimator_user_view(search_term)


@mcp.tool()
def get_multiply_estimate_details(estimate_id: int) -> dict[str, Any]:
    """Fetch full Multiply estimate details for an estimate id from search_multiply_client_quotations / estimator user-view."""
    return fetch_estimate_details(estimate_id)


@mcp.tool()
def clevertap_realtime_active_users() -> dict[str, Any]:
    """CleverTap real-time active user counts for the past five minutes."""
    return get_realtime_active_users_now()


@mcp.tool()
def clevertap_user_profile_and_events(identity: str) -> dict[str, Any]:
    """Fetch one CleverTap user by identity: profile attributes (profileData) and event summaries (events).

    Use the returned JSON to summarize engagement, notable events, recency (e.g. first_seen / last_seen),
    and relevant profile fields for the user.
    """
    return get_user_profile_by_identity(identity)


@mcp.tool()
def clevertap_event_trends_15_days(
    event_name: str,
    trend_type: str = "daily",
    sum_event_prop: str | None = None,
    unique: bool = False,
) -> dict[str, Any]:
    """Fetch CleverTap event trends for the last 15 days (today-14 .. today, inclusive).

    Calls POST /1/counts/trends.json with `from`/`to` as YYYYMMDD ints and a single
    group named "trend". If CleverTap returns {"status": "partial", "req_id": ...}
    the client automatically polls GET /1/counts/trends.json?req_id=... until the
    final result is ready (bounded retries); the caller always receives the final
    resolved JSON (or the last partial payload if polling is exhausted).

    Parameters:
      event_name: Exact CleverTap event name to analyze (e.g. "Charged", "App Launched").
      trend_type: Bucket granularity — "daily" (YYYYMMDD keys), "weekly" (YYYYWW),
                  or "monthly" (YYYYMM). Use "daily" for a 15-day window.
      sum_event_prop: Optional integer event property to SUM per bucket (e.g. "Amount"
                      on a Charged event to get revenue trend). Omit to get event counts.
      unique: False (default) returns event-occurrence counts; True returns unique
              profile counts (how many distinct users triggered the event per bucket).

    Returns:
      CleverTap JSON. On success, contains a "trend" group mapping bucket keys
      (YYYYMMDD/YYYYWW/YYYYMM) to counts or summed values. Useful for summarizing
      event volume, day-over-day change, peaks/dips, and engagement patterns.
    """
    return get_event_trends_last_15_days(
        event_name=event_name,
        trend_type=trend_type,
        sum_event_prop=sum_event_prop,
        unique=unique,
    )


# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"



# Run with streamable HTTP transport
if __name__ == "__main__":
    mcp.run()