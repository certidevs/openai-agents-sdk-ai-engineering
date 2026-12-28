import asyncio
import sys
from pathlib import Path

from agents import Agent, Runner, UserError, set_tracing_disabled
from agents.mcp import MCPServerStdio
from agents.testing import ScriptedModel, assistant_message, function_call

# En este repositorio los ejemplos se ejecutan desde la raíz, así que los
# servidores se lanzan con la ruta de su propia carpeta.
SERVIDOR_PEDIDOS = str(Path(__file__).resolve().parent / "servidor_pedidos.py")
SERVIDOR_ENVIOS = str(Path(__file__).resolve().parent / "servidor_envios.py")

INSTRUCCIONES = (
    "Eres la atención al cliente de la tienda Brújula. "
    "Responde en español, en texto plano y en menos de 60 palabras."
)


def servidores():
    pedidos = MCPServerStdio(
        name="pedidos",
        params={"command": sys.executable, "args": [SERVIDOR_PEDIDOS]},
        cache_tools_list=True,
    )
    envios = MCPServerStdio(
        name="envios",
        params={"command": sys.executable, "args": [SERVIDOR_ENVIOS]},
        cache_tools_list=True,
    )
    return pedidos, envios


async def main():
    set_tracing_disabled(True)
    pregunta = "¿Dónde está el envío del pedido 56128?"
    pedidos, envios = servidores()
    async with pedidos, envios:
        agente = Agent(
            name="Devoluciones",
            instructions=INSTRUCCIONES,
            model="gpt-6-luna",
            mcp_servers=[pedidos, envios],
        )
        try:
            await Runner.run(agente, pregunta)
        except UserError as error:
            print("Sin prefijo:", str(error)[:120])

    pedidos, envios = servidores()
    async with pedidos, envios:
        modelo = ScriptedModel([
            [function_call("mcp_envios__consultar_pedido", {"numero": "56128"}, call_id="c1")],
            [assistant_message("El pedido 56128 se envía con Mensajería Sur. Puedes seguirlo con el código MS-56128.")],
        ])
        agente = Agent(
            name="Devoluciones",
            instructions=INSTRUCCIONES,
            model=modelo,
            mcp_servers=[pedidos, envios],
            mcp_config={"include_server_in_tool_names": True},
        )
        resultado = await Runner.run(agente, pregunta)
        for elemento in resultado.new_items:
            if type(elemento).__name__ == "ToolCallItem":
                print("Con prefijo, llamada:", elemento.raw_item.name)
        print("Respuesta:", resultado.final_output)
        modelo.assert_complete()


if __name__ == "__main__":
    asyncio.run(main())
