import asyncio

from agents.mcp import MCPServerStreamableHttp


async def main():
    async with MCPServerStreamableHttp(
        name="DeepWiki",
        params={"url": "https://mcp.deepwiki.com/mcp", "timeout": 15},
        client_session_timeout_seconds=15,
    ) as servidor:
        herramientas = await servidor.list_tools()
        print("Herramientas:", [h.name for h in herramientas])


if __name__ == "__main__":
    asyncio.run(main())
