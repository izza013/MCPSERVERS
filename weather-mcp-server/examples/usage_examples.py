"""Small local smoke test for the weather MCP server."""

import asyncio

from weather_mcp.server import get_current_weather


async def run() -> None:
    print(await get_current_weather("London"))


if __name__ == "__main__":
    asyncio.run(run())
