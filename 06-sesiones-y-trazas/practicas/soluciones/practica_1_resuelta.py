"""Solución de la práctica 1 del módulo 6: llamadas huérfanas y deshacer turno.

La misma comprobación que la práctica, con las tres piezas escritas.

    uv run python 06-sesiones-y-trazas/practicas/soluciones/practica_1_resuelta.py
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
    resultados = {
        e.get("call_id")
        for e in elementos
        if e.get("type") == "function_call_output"
    }
    return [
        indice
        for indice, elemento in enumerate(elementos)
        if elemento.get("type") == "function_call"
        and elemento.get("call_id") not in resultados
    ]


def sin_ultimo_turno(elementos: list[dict]) -> list[dict]:
    """Una lista nueva sin el último turno, sin tocar la que recibes."""
    limite = len(elementos)
    for indice, elemento in enumerate(elementos):
        if elemento.get("role") == "user":
            limite = indice
    return list(elementos[:limite])


async def revisar(sesion: SQLiteSession) -> list[int]:
    """Los índices huérfanos de lo que hay guardado en la sesión."""
    return llamadas_huerfanas(await sesion.get_items())


def guion() -> ScriptedModel:
    """Pide la anulación, que se para, y contesta al reanudar."""
    return ScriptedModel(
        [
            [function_call("anular_pedido", {"pedido_id": "56265"}, call_id="c1")],
            [assistant_message("Pedido anulado.")],
        ]
    )


async def conversar(sesion: SQLiteSession) -> SQLiteSession:
    """Deja la conversación pausada, como la que se PARA la lección."""
    agente = Agent(name="Atencion", model=guion(), tools=[anular_pedido])
    resultado = await Runner.run(
        agente, "Anula el pedido 56265.", session=sesion, run_config=SIN_TRAZAS
    )
    assert resultado.interruptions, "La ejecución debió quedarse esperando aprobación"
    return sesion


if __name__ == "__main__":
    elementos = [
        {"role": "user", "content": "anula"},
        {"type": "function_call", "name": "anular", "call_id": "c1"},
        {"type": "function_call", "name": "facturar", "call_id": "c2"},
        {"type": "function_call_output", "call_id": "c2", "output": "hecho"},
        {"role": "assistant", "content": "hecho"},
    ]
    assert llamadas_huerfanas(elementos) == [1]
    assert llamadas_huerfanas(elementos[2:4]) == []

    desordenada = [
        {"type": "function_call", "call_id": "c1"},
        {"role": "assistant", "content": "un momento"},
        {"type": "function_call_output", "call_id": "c1", "output": "hecho"},
    ]
    assert llamadas_huerfanas(desordenada) == []

    charla = [
        {"role": "user", "content": "hola"},
        {"role": "assistant", "content": "hola"},
        {"role": "user", "content": "anula"},
        {"type": "function_call", "call_id": "c3"},
        {"type": "function_call_output", "call_id": "c3", "output": "hecho"},
    ]
    cortada = sin_ultimo_turno(charla)
    assert cortada == charla[:2]
    assert len(charla) == 5
    assert sin_ultimo_turno(charla[:2]) == []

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
    print("Práctica 1 resuelta")