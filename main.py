"""
FastMCP quickstart example.

Run from the repository root:
    uv run examples/snippets/servers/fastmcp_quickstart.py
"""

from typing import Any

from mcp.server.fastmcp import FastMCP

from multiply_client import search_estimator_user_view

# Create an MCP server
mcp = FastMCP("Demo", json_response=True)


# Add an addition tool
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b


@mcp.tool()
def search_multiply_client_quotations(search_term: str) -> dict[str, Any]:
    """Search Multiply estimator user view by client name."""
    return search_estimator_user_view(search_term)


# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    return f"Hello, {name}!"



# Run with streamable HTTP transport
if __name__ == "__main__":
    mcp.run()