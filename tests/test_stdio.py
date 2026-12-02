"""End-to-end MCP handshake and tools through a real subprocess/stdio session."""

import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


def test_installed_server_protocol(tmp_path):
    async def exercise():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "spielerplus_mcp.server"],
            cwd=str(tmp_path),
            env={
                "SPIELERPLUS_CALENDARS": "{}",
                "SPIELERPLUS_TIMEZONE": "Europe/Berlin",
            },
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                listed = await session.list_tools()
                assert {tool.name for tool in listed.tools} == {
                    "list_teams",
                    "list_events",
                }
                for name in ["list_teams", "list_events"]:
                    result = await session.call_tool(name, {})
                    assert not result.isError
                    assert result.structuredContent == {"result": []} or any(
                        json.loads(c.text) == []
                        for c in result.content
                        if hasattr(c, "text")
                    )
                error = await session.call_tool("list_events", {"team": "missing"})
                assert error.isError
                assert "Unknown team" in str(error.content)

    asyncio.run(asyncio.wait_for(exercise(), timeout=30))
