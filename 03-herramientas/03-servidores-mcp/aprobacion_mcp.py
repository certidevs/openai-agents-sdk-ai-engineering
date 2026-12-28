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

SOLO_LECTURA = {
    "consultar_pedido",
    "consultar_envio",
    "consultar_factura",
    "consultar_existencias",
}


def pedir_aprobacion(run_context, agent, tool):
    return tool.name not in SOLO_LECTURA


async def main():
    async with MCPServerStdio(
        name="pedidos",
        params={"command": sys.executable, "args": [SERVIDOR]},
        cache_tools_list=True,
        require_approval=pedir_aprobacion,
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
        resultado = await Runner.run(agente, "Anula el pedido 56266, por favor.")
        for pendiente in resultado.interruptions:
            print("Pendiente de aprobación:", pendiente.name, pendiente.arguments)
        print("Respuesta final:", resultado.final_output)


if __name__ == "__main__":
    asyncio.run(main())
