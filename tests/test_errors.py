"""tool_errors: expected failures reach the client with their message."""
import asyncio
import re

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from tpch_mcp.browser import BlockedError
from tpch_mcp.errors import tool_errors



async def _raise(exc):
    await asyncio.sleep(0)
    raise exc


@pytest.mark.parametrize("exc", [
    ValueError("Unknown category 'Computers'; use find_category or list_categories"),
    BlockedError("toppreise.ch refused the page /x (status 403)"),
    RuntimeError("HTTP 500 for /x"),
])
async def test_expected_errors_become_tool_errors(exc):
    with pytest.raises(ToolError, match=re.escape(str(exc))):
        await tool_errors(_raise(exc))


async def test_bugs_stay_crashes():
    with pytest.raises(KeyError):
        await tool_errors(_raise(KeyError("price")))


async def test_server_sends_the_message():
    from tpch_mcp import server

    async def boom(*_a, **_k):
        raise ValueError("Unknown category 'Computers'; use find_category or list_categories")

    async def close():
        pass

    server._tp = type("T", (), {"get_top_list": staticmethod(boom), "close": staticmethod(close)})()
    try:
        from mcp import Client
        async with Client(server.mcp) as c:
            r = await c.call_tool("get_top_list", {"category_id": "Computers"})
        assert r.is_error and "Unknown category 'Computers'" in r.content[0].text
    finally:
        server._tp = None
