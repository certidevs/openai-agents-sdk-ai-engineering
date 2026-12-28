import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv
from agents import Agent, Runner
from agents.mcp import MCPServerStdio, create_static_tool_filter

from ajustes import elegir_modelo

load_dotenv()
# En este repositorio los ejemplos se ejecutan desde la raíz, así que el servidor
# se lanza con la ruta de su propia carpeta.
SERVIDOR = str(Path(__file__).resolve().parent / "servidor_pedidos.py")


async def main():
    filtro = create_static_tool_filter(
        allowed_tool_names=["consultar_pedido", "consultar_envio"]
    )
    async with MCPServerStdio(
        name="pedidos",
        params={"command": sys.executable, "args": [SERVIDOR]},
        cache_tools_list=True,
        tool_filter=filtro,
    ) as servidor:
        herramientas = await servidor.list_tools()
        print("Herramientas que ve el agente:", [h.name for h in herramientas])
        agente = Agent(
            name="Devoluciones",
            instructions=(
                "Eres la atención al cliente de la tienda Brújula. "
                "Responde en español, en texto plano y en menos de 60 palabras."
            ),
            model=elegir_modelo() or "gpt-6-luna",
            mcp_servers=[servidor],
        )
        resultado = await Runner.run(agente, "¿Me das la factura del pedido 56128?")
        llamadas = [
            e.raw_item.name for e in resultado.new_items
            if type(e).__name__ == "ToolCallItem"
        ]
        print("Llamadas:", llamadas)
        print("Respuesta:", resultado.final_output)


if __name__ == "__main__":
    asyncio.run(main())
