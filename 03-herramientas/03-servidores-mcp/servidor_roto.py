import asyncio

from agents.mcp import MCPServerStdio


async def main():
    try:
        async with MCPServerStdio(
            name="roto",
            params={"command": "servidor_que_no_existe", "args": []},
        ) as servidor:
            print("Servidor arrancado:", servidor.name)
    except FileNotFoundError as error:
        print("No arranca el servidor:", error)


if __name__ == "__main__":
    asyncio.run(main())
