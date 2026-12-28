"""Comprueba lo de la lección sin llamar a la API: pausar, reanudar y deshacer.

Usa `ScriptedModel`, un modelo de pega que responde lo que le escribes en un
guion, así que no gasta saldo y se puede ejecutar las veces que haga falta. Tres
cosas:

1. Una ejecución que se para pidiendo aprobación y se reanuda con la MISMA sesión:
   la llamada y su resultado acaban en el mismo historial.
2. `pop_item()` dos veces deja el turno a medias; el bucle `deshacer_turno` lo
   quita entero, hasta el mensaje del cliente.
3. `clear_session()` borra esa conversación sin tocar las demás.

    uv run python 06-sesiones-y-trazas/01-sesiones/comprobar_sesiones.py
"""

import asyncio

from agents import Agent, RunConfig, Runner, SQLiteSession
from agents.decorators import tool
from agents.testing import ScriptedModel, assistant_message, function_call

SIN_TRAZAS = RunConfig(tracing_disabled=True)
FICHERO = "conversaciones-prueba.db"


@tool(needs_approval=True)
def anular_pedido(pedido_id: str) -> str:
    """Anula un pedido."""
    return f"Pedido {pedido_id} anulado."


async def elementos(sesion: SQLiteSession) -> list[dict]:
    """Los elementos guardados en la conversación, en orden."""
    return await sesion.get_items()


async def tipos(sesion: SQLiteSession) -> list[str]:
    """El tipo de cada elemento guardado, en orden."""
    return [elemento.get("role") or elemento["type"] for elemento in await elementos(sesion)]


def agente_con(guion: ScriptedModel) -> Agent:
    return Agent(name="Atencion", model=guion, tools=[anular_pedido])


def guion_anulacion() -> ScriptedModel:
    """Tres pasos: una pregunta contestada y la anulación con su aprobación."""
    return ScriptedModel(
        [
            [assistant_message("Puedes cambiar de talla sin coste.")],
            [function_call("anular_pedido", {"pedido_id": "56265"}, call_id="anulo")],
            [assistant_message("Pedido anulado.")],
        ]
    )


async def deshacer_turno(sesion: SQLiteSession) -> None:
    """Quita elementos hasta llegar al mensaje del cliente."""
    while elemento := await sesion.pop_item():
        if elemento.get("role") == "user":
            break


async def main() -> None:
    memoria = SQLiteSession("aprobacion", FICHERO)
    await memoria.clear_session()
    guion = guion_anulacion()
    prueba = agente_con(guion)

    # Un turno entero antes, para que deshacer tenga algo que dejar.
    await Runner.run(
        prueba, "¿Puedo cambiar de talla?", session=memoria, run_config=SIN_TRAZAS
    )
    pausa = await Runner.run(
        prueba, "Anula el pedido 56265.", session=memoria, run_config=SIN_TRAZAS
    )
    assert len(pausa.interruptions) == 1, pausa.interruptions
    print("Al pausar:  ", await tipos(memoria))

    estado = pausa.to_state()
    estado.approve(pausa.interruptions[0])
    await Runner.run(prueba, estado, session=memoria, run_config=SIN_TRAZAS)
    print("Al reanudar:", await tipos(memoria))
    guion.assert_complete()

    # Reanudar con otra sesión dejaría el resultado en un historial distinto.
    vacia = SQLiteSession("aprobacion-otra", FICHERO)
    print("Sesión nueva:", await tipos(vacia))
    assert await tipos(vacia) == []

    # Un pop por la respuesta y otro por la petición deja el turno a medias.
    await memoria.pop_item()
    await memoria.pop_item()
    print("Tras dos pop:", await tipos(memoria))

    await deshacer_turno(memoria)
    print("Sin el turno:", await tipos(memoria))
    assert await tipos(memoria) == ["user", "assistant"]

    await memoria.clear_session()
    print("Tras borrar: ", await tipos(memoria))
    assert await tipos(memoria) == []
    # La conversación de otro identificador sigue intacta.
    assert await tipos(vacia) == []

    print()
    print("Comprobado: reanudar exige la misma sesión y deshacer quita el turno entero.")


if __name__ == "__main__":
    asyncio.run(main())