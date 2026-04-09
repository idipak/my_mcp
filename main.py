"""
FastMCP quickstart example.

Run from the repository root:
    uv run examples/snippets/servers/fastmcp_quickstart.py
"""

from typing import Any

from mcp.server.fastmcp import FastMCP

from clevertap_client import get_realtime_active_users_now, get_user_profile_by_identity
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


# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"



# Run with streamable HTTP transport
if __name__ == "__main__":
    mcp.run()