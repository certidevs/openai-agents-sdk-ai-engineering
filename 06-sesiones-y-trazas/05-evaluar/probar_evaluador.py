"""Probar el código del evaluador sin modelo: el revisor y sus formas.

Evaluar mide lo que contesta un modelo real. Otra cosa es probar tu código, por
ejemplo que el revisor devuelve un objeto `Revision` y que una respuesta con otra
forma salta `ModelBehaviorError`. Con `ScriptedModel` escribes tú la respuesta del
modelo, así que esto no gasta saldo y se pasa en cada cambio del código.

Aquí también se comprueban las reglas en código con respuestas de mentira: un caso
que pasa, uno que falla por un dato prohibido y uno porque falta la herramienta.

    uv run python 06-sesiones-y-trazas/05-evaluar/probar_evaluador.py
"""

import asyncio

from agents import Agent, ModelBehaviorError, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

from casos import CASOS, normalizar, cumple
from revisor import crear_revisor

SIN_TRAZAS = RunConfig(tracing_disabled=True)
VALIDA = (
    '{"veredictos": [{"version": "A", "repeticion": 1, '
    '"adecuada": true, "motivo": "Correcta."}]}'
)
ROTA = '{"veredictos": "ninguno"}'


async def main() -> None:
    guion = ScriptedModel([[assistant_message(VALIDA)], [assistant_message(ROTA)]])
    prueba: Agent = crear_revisor().clone(model=guion)

    salida = await Runner.run(prueba, "Revisa.", run_config=SIN_TRAZAS)
    print(type(salida.final_output).__name__, salida.final_output.veredictos[0].adecuada)
    assert salida.final_output.veredictos[0].adecuada is True

    try:
        await Runner.run(prueba, "Revisa.", run_config=SIN_TRAZAS)
    except ModelBehaviorError:
        print("Una respuesta con otra forma lanza ModelBehaviorError")
    else:
        raise AssertionError("Una forma que no es Revision debió saltar un error")
    guion.assert_complete()

    # Las reglas en código, con respuestas escritas a mano.
    caso = CASOS[0]
    assert cumple(caso, "El pedido 52878 está Devuelto.", ["consultar_pedido"])
    assert not cumple(caso, "El pedido 52878 está en camino.", ["consultar_pedido"])
    assert not cumple(caso, "Está Devuelto.", []), "falta la herramienta"
    assert normalizar("Está Devuelto, ¡ya!") == "esta devuelto ya"
    print("Reglas en código: pasa, prohíbe y exige la herramienta.")
    print("Comprobado: se puede probar el evaluador sin llamar a la API.")


if __name__ == "__main__":
    asyncio.run(main())