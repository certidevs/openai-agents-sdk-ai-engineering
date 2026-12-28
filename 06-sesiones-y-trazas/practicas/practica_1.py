"""Práctica 1: una conversación sin llamadas huérfanas.

Una ejecución que se para pidiendo aprobación deja en la sesión la pregunta y la
petición de la herramienta, sin su resultado. Si reanudas con otra sesión, ese
resultado va a parar a un historial distinto y en el tuyo se queda una llamada
huérfana: un `function_call` cuyo `function_call_output` no llega nunca. La API
puede rechazar esa conversación, y aunque no lo haga, el historial miente.

Te faltan tres piezas:

1. `llamadas_huerfanas(elementos)`: los índices de los elementos `function_call`
   que no tienen su `function_call_output`. Se emparejan por `call_id`, y un
   resultado puede llegar en cualquier posición después de la llamada.
2. `sin_ultimo_turno(elementos)`: una lista nueva sin el último turno, es decir,
   sin el último mensaje del cliente y todo lo que venga después. No modifies la
   lista que recibes.
3. `revisar(sesion)`: los índices huérfanos de una sesión, leídos con
   `await sesion.get_items()`.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 06-sesiones-y-trazas/practicas/practica_1.py

No llama a la API: la conversación la escribe un guion con `ScriptedModel`. La
solución está en `soluciones/practica_1_resuelta.py`.
"""

import asyncio

from agents import Agent, RunConfig, Runner, SQLiteSession
from agents.decorators import tool
from agents.testing import ScriptedModel, assistant_message, function_call

SIN_TRAZAS = RunConfig(tracing_disabled=True)
FICHERO = "practica-1.db"


@tool(needs_approval=True)
def anular_pedido(pedido_id: str) -> str:
    """Anula un pedido."""
    return f"Pedido {pedido_id} anulado."


def llamadas_huerfanas(elementos: list[dict]) -> list[int]:
    """Los índices de las llamadas a herramientas que se quedan sin resultado."""
    raise NotImplementedError("Falta escribir llamadas_huerfanas().")


def sin_ultimo_turno(elementos: list[dict]) -> list[dict]:
    """Una lista nueva sin el último turno, sin tocar la que recibes."""
    raise NotImplementedError("Falta escribir sin_ultimo_turno().")


async def revisar(sesion: SQLiteSession) -> list[int]:
    """Los índices huérfanos de lo que hay guardado en la sesión."""
    raise NotImplementedError("Falta escribir revisar().")


def guion() -> ScriptedModel:
    """Pide la anulación, que se para, y contesta al reanudar."""
    return ScriptedModel(
        [
            [function_call("anular_pedido", {"pedido_id": "56265"}, call_id="c1")],
            [assistant_message("Pedido anulado.")],
        ]
    )


async def conversar(sesion: SQLiteSession) -> SQLiteSession:
    """Deja la conversación pausada, como la que se PARA la lección. Ya está hecho."""
    agente = Agent(name="Atencion", model=guion(), tools=[anular_pedido])
    resultado = await Runner.run(
        agente, "Anula el pedido 56265.", session=sesion, run_config=SIN_TRAZAS
    )
    assert resultado.interruptions, "La ejecución debió quedarse esperando aprobación"
    return sesion


if __name__ == "__main__":
    # 1. La regla, con elementos escritos a mano.
    elementos = [
        {"role": "user", "content": "anula"},
        {"type": "function_call", "name": "anular", "call_id": "c1"},
        {"type": "function_call", "name": "facturar", "call_id": "c2"},
        {"type": "function_call_output", "call_id": "c2", "output": "hecho"},
        {"role": "assistant", "content": "hecho"},
    ]
    assert llamadas_huerfanas(elementos) == [1], llamadas_huerfanas(elementos)
    assert llamadas_huerfanas(elementos[2:4]) == []

    # El resultado puede llegar después de otras cosas.
    desordenada = [
        {"type": "function_call", "call_id": "c1"},
        {"role": "assistant", "content": "un momento"},
        {"type": "function_call_output", "call_id": "c1", "output": "hecho"},
    ]
    assert llamadas_huerfanas(desordenada) == []

    # 2. Quitar el último turno, sin tocar la lista de entrada.
    charla = [
        {"role": "user", "content": "hola"},
        {"role": "assistant", "content": "hola"},
        {"role": "user", "content": "anula"},
        {"type": "function_call", "call_id": "c3"},
        {"type": "function_call_output", "call_id": "c3", "output": "hecho"},
    ]
    cortada = sin_ultimo_turno(charla)
    assert cortada == charla[:2], cortada
    assert len(charla) == 5, "no hay que modificar la lista que recibes"
    assert sin_ultimo_turno(charla[:2]) == []

    # 3. La sesión de verdad: al pausar, la llamada se queda huérfana.
    async def comprobar_sesion() -> None:
        sesion = SQLiteSession("aprobacion", FICHERO)
        await sesion.clear_session()
        await conversar(sesion)
        huerfanas = await revisar(sesion)
        assert huerfanas == [1], huerfanas
        print("Al pausar, la llamada se queda huérfana en el índice", huerfanas)

        limpios = sin_ultimo_turno(await sesion.get_items())
        assert llamadas_huerfanas(limpios) == []
        print("Sin el último turno no queda ninguna")

        await sesion.clear_session()

    asyncio.run(comprobar_sesion())
    print("Práctica 1 superada: el historial no se queda llamadas a medias")