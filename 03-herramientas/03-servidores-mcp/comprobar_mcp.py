import asyncio
import sys
from pathlib import Path

from agents import Agent, Runner
from agents.mcp import MCPServerStdio
from agents import set_tracing_disabled
from agents.testing import ScriptedModel, assistant_message, function_call

# En este repositorio los ejemplos se ejecutan desde la raíz, así que el servidor
# se lanza con la ruta de su propia carpeta.
SERVIDOR = str(Path(__file__).resolve().parent / "servidor_pedidos.py")


async def main():
    set_tracing_disabled(True)
    modelo = ScriptedModel([
        [function_call("consultar_pedido", {"pedido_id": "56128"}, call_id="c1")],
        [assistant_message("Tu pedido 56128 está entregado.")],
    ])
    async with MCPServerStdio(
        name="pedidos",
        params={"command": sys.executable, "args": [SERVIDOR]},
        cache_tools_list=True,
    ) as servidor:
        agente = Agent(
            name="Devoluciones",
            instructions="Responde en español.",
            model=modelo,
            mcp_servers=[servidor],
        )
        resultado = await Runner.run(agente, "¿En qué estado está mi pedido 56128?")
    llamada = next(i for i in resultado.new_items
                   if type(i).__name__ == "ToolCallItem")
    salida = next(i for i in resultado.new_items
                  if type(i).__name__ == "ToolCallOutputItem")
    assert llamada.raw_item.name == "consultar_pedido"
    assert "Entregado" in str(salida.output)
    modelo.assert_complete()
    print("Salida del servidor:", salida.output)
    print("Respuesta:", resultado.final_output)


if __name__ == "__main__":
    asyncio.run(main())
