"""Make tool failures reach the client with their message.

The MCP SDK only passes a ToolError's message to the client. Any other exception counts as a
crash, and the client gets a bare "Error executing tool X" without the hint (unknown category, bad
filter value, site blocked or timed out) that lets the model correct its call.
"""
from collections.abc import Awaitable
from typing import TypeVar

from mcp.server.mcpserver.exceptions import ToolError
from playwright.async_api import TimeoutError as PlaywrightTimeoutError

T = TypeVar("T")

# Bad arguments (ValueError), site refusals and HTTP errors (RuntimeError, incl. BlockedError),
# and timeouts. Anything else is a real bug and stays a crash.
EXPECTED_ERRORS = (ValueError, RuntimeError, PlaywrightTimeoutError, TimeoutError)


async def tool_errors(work: Awaitable[T]) -> T:
    """Await `work`, turning expected failures into ToolError so their message reaches the client."""
    try:
        return await work
    except ToolError:
        raise
    except EXPECTED_ERRORS as e:
        raise ToolError(str(e) or type(e).__name__) from e
