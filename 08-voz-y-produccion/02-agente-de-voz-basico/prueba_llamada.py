import asyncio

from agents import RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

from llamada import AGENTE, Llamada


async def main():
    modelo = ScriptedModel(
        [
            [function_call("consultar_pedido", {"numero": "56226"}, call_id="c1")],
            [assistant_message("No está a su nombre.")],
        ]
    )
    await Runner.run(
        AGENTE.clone(model=modelo),
        "Mi pedido es el 56226.",
        context=Llamada("Alba López"),  # el 56226 es de Sofía García
        run_config=RunConfig(tracing_disabled=True),
    )
    devuelto = modelo.last_call.input[-1]["output"]
    assert "no está a nombre" in devuelto, f"Se han dado datos ajenos: {devuelto}"
    print("Correcto: los datos de otra persona no llegan al modelo.")


asyncio.run(main())
