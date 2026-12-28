"""Guardar el caso como prueba, sin llamar a la API.

`ScriptedModel` sustituye al modelo por un guion: pide el pedido y contesta
cualquier cosa. La prueba no mira la respuesta, sino lo que la herramienta le
entrega al modelo, que es lo que estaba roto.

Se ejecuta dos veces con el mismo caso: con el desfase puesto tiene que fallar, y
el mensaje del `AssertionError` enseña justo lo que recibió el modelo; con la
herramienta arreglada tiene que pasar. Si alguna de las dos no pasa, el script
sale con un error.

No gasta saldo: pásala en cada cambio del código.

    uv run python 06-sesiones-y-trazas/04-depurar/probar_caso.py
"""

import asyncio

from agents import RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

import consultas
from consultas import PEDIDO, PREGUNTA, crear_agente

SIN_TRAZAS = RunConfig(tracing_disabled=True)


async def probar_caso() -> str:
    """Ejecuta el caso y devuelve lo que la herramienta le entregó al modelo."""
    guion = ScriptedModel(
        [
            [function_call("consultar_pedido", {"pedido_id": PEDIDO}, call_id="c1")],
            [assistant_message("Hecho.")],
        ]
    )
    agente = crear_agente().clone(model=guion)
    await Runner.run(agente, PREGUNTA, run_config=SIN_TRAZAS)
    recibido = guion.last_call.input[-1]["output"]
    assert "Devuelto" in recibido and "2025-01-02" in recibido, recibido
    return recibido


async def main() -> None:
    consultas.DESFASE = 1
    try:
        await probar_caso()
    except AssertionError as error:
        print("Con el fallo puesto, la prueba falla y enseña:")
        print("   ", error)
    else:
        raise AssertionError("La prueba pasó con la herramienta rota")

    consultas.DESFASE = 0
    recibido = await probar_caso()
    print("Caso 52878 superado:", recibido)


if __name__ == "__main__":
    asyncio.run(main())