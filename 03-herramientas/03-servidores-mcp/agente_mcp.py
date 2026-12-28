import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv
from agents import Agent, Runner
from agents.mcp import MCPServerStdio

from ajustes import elegir_modelo

load_dotenv()
# En este repositorio los ejemplos se ejecutan desde la raíz, así que el servidor
# se lanza con la ruta de su propia carpeta.
SERVIDOR = str(Path(__file__).resolve().parent / "servidor_pedidos.py")


async def main():
    async with MCPServerStdio(
        name="pedidos",
        params={"command": sys.executable, "args": [SERVIDOR]},
        cache_tools_list=True,
    ) as servidor:
        agente = Agent(
            name="Devoluciones",
            instructions=(
                "Eres la atención al cliente de la tienda Brújula. "
                "Responde en español, en texto plano y en menos de 60 palabras."
            ),
            model=elegir_modelo() or "gpt-6-luna",
            mcp_servers=[servidor],
        )
        herramientas = await servidor.list_tools()
        print("Herramientas del servidor:", ", ".join(h.name for h in herramientas))
        resultado = await Runner.run(agente, "¿En qué estado está mi pedido 56128?")
        for elemento in resultado.new_items:
            if type(elemento).__name__ == "ToolCallItem":
                print("Llamada:", elemento.raw_item.name, elemento.raw_item.arguments)
        print("Respuesta:", resultado.final_output)


if __name__ == "__main__":
    asyncio.run(main())
