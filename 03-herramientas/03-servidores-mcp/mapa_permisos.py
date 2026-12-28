import asyncio
import sys

from agents import Agent, Runner, set_tracing_disabled
from agents.mcp import MCPServerStdio
from agents.testing import ScriptedModel, assistant_message, function_call

set_tracing_disabled(True)
SOLO_LECTURA = {"consultar_pedido"}
POLITICAS = {
    "mapa": {"anular_pedido": "always", "*": "always"},
    "always": "always",
    "permitidas": lambda ctx, ag, tool: tool.name not in SOLO_LECTURA,
}


async def main():
    args = {"pedido_id": "56266", "direccion": "Calle Mayor 10"}
    for nombre, politica in POLITICAS.items():
        modelo = ScriptedModel([
            [function_call("cambiar_direccion", args, call_id="c1")],
            [assistant_message("Cambio completado.")],
        ])
        async with MCPServerStdio(
            name="pedidos",
            params={"command": sys.executable, "args": ["servidor_pedidos.py"]},
            cache_tools_list=True,
            require_approval=politica,
        ) as servidor:
            agente = Agent(name="Devoluciones", model=modelo, mcp_servers=[servidor])
            resultado = await Runner.run(agente, "Cambia la dirección del 56266")
        if resultado.interruptions:
            print(f"{nombre}: parada para aprobar {resultado.interruptions[0].name}")
        else:
            print(f"{nombre}: ejecutada sin aprobación ({resultado.final_output})")


if __name__ == "__main__":
    asyncio.run(main())
