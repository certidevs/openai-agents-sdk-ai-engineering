"""Práctica 2: cortar un ciclo de traspasos.

Dos agentes que se derivan el uno al otro dan vueltas para siempre. El corte lo
pone `max_turns`, y cuando salta hay que saber en qué punto se quedó la
ejecución. Te falta una pieza.

1. `ejecutar_con_limite(limite)`: ejecuta el par de agentes con ese
   `max_turns`, captura `MaxTurnsExceeded` y devuelve una tupla con cuántas
   llamadas al modelo hubo y el nombre del agente donde se quedó. Si la ejecución
   no salta el límite, devuelve las llamadas y el agente final también.

`pares_en_ciclo()` ya está hecho: dos agentes simulados que se derivan el uno al
otro.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 04-orquestacion/practicas/practica_2.py

Las comprobaciones no gastan saldo y comprueban dos límites distintos. La
solución está en `soluciones/practica_2_resuelta.py`.
"""

from agents import Agent, RunConfig, Runner
from agents.exceptions import MaxTurnsExceeded
from agents.testing import ScriptedModel, function_call

CONFIG = RunConfig(tracing_disabled=True)
PREGUNTA = "Quiero devolver el pedido 56128."


def pares_en_ciclo() -> Agent:
    """Recepcion y Devoluciones que se derivan el uno al otro. Ya está hecho."""
    modelo_recepcion = ScriptedModel(
        [
            [function_call("transfer_to_devoluciones", {}, call_id="r1")],
            [function_call("transfer_to_devoluciones", {}, call_id="r2")],
        ]
    )
    modelo_devoluciones = ScriptedModel(
        [[function_call("transfer_to_recepcion", {}, call_id="d1")]]
    )
    recepcion = Agent(
        name="Recepcion",
        instructions="Deriva a Devoluciones.",
        model=modelo_recepcion,
    )
    devoluciones = Agent(
        name="Devoluciones",
        instructions="Deriva a Recepcion.",
        model=modelo_devoluciones,
    )
    recepcion.handoffs = [devoluciones]
    devoluciones.handoffs = [recepcion]
    return recepcion


def ejecutar_con_limite(limite: int) -> tuple[int, str]:
    """Cuántas llamadas al modelo hubo y en qué agente se quedó."""
    raise NotImplementedError("Falta escribir ejecutar_con_limite().")


if __name__ == "__main__":
    assert ejecutar_con_limite(3) == (3, "Devoluciones"), (
        "Con tres turnos se para en Devoluciones"
    )
    assert ejecutar_con_limite(2) == (2, "Recepcion"), (
        "Con dos turnos se para en Recepcion"
    )
    print("Práctica 2 superada: el ciclo se corta y se sabe dónde quedó")
