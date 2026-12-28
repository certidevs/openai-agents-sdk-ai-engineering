import asyncio

from agents.mcp import MCPServerManager, MCPServerStreamableHttp


async def main():
    bueno = MCPServerStreamableHttp(
        name="DeepWiki",
        params={"url": "https://mcp.deepwiki.com/mcp", "timeout": 15},
        client_session_timeout_seconds=15,
    )
    caido = MCPServerStreamableHttp(
        name="Caido",
        params={"url": "http://127.0.0.1:9/mcp", "timeout": 3},
        client_session_timeout_seconds=3,
    )
    async with MCPServerManager(
        [bueno, caido], connect_timeout_seconds=10
    ) as manager:
        print("Activos:", [s.name for s in manager.active_servers])
        print("Caídos:", [s.name for s in manager.failed_servers])
        for servidor, error in manager.errors.items():
            print("Error:", servidor.name, type(error).__name__)


if __name__ == "__main__":
    asyncio.run(main())
