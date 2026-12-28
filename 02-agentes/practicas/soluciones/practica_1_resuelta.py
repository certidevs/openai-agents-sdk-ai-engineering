"""Solución de la práctica 1: una salida que la aplicación puede usar.

Ejecuta las mismas comprobaciones que `practica_1.py`, con las funciones hechas.

    uv run python 02-agentes/practicas/soluciones/practica_1_resuelta.py
"""

import sys
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.exceptions import ModelBehaviorError
from agents.testing import ScriptedModel, assistant_message

# La práctica y la solución comparten el contrato y los textos del guion.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from practica_1 import (  # noqa: E402
    COMPLETO,
    INCOMPLETO,
    INSTRUCCIONES,
    Ticket,
)


def crear_agente(modelo: object) -> Agent:
    return Agent(
        name="Clasificador",
        instructions=INSTRUCCIONES,
        model=modelo,
        output_type=Ticket,
    )


def responder(agente: Agent, mensaje: str):
    return Runner.run_sync(
        agente, mensaje, run_config=RunConfig(tracing_disabled=True)
    )


def leer_ticket(resultado) -> tuple[str, str]:
    ticket = resultado.final_output
    return ticket.categoria, ticket.urgencia


if __name__ == "__main__":
    agente = crear_agente("gpt-6-luna")
    assert agente.output_type is Ticket, "El contrato es Ticket"

    modelo = ScriptedModel([[assistant_message(COMPLETO)]])
    resultado = responder(crear_agente(modelo), "Quiero cambiar la talla.")
    assert isinstance(resultado.final_output, Ticket)
    assert leer_ticket(resultado) == ("devolucion", "normal")

    roto = ScriptedModel([[assistant_message(INCOMPLETO)]])
    try:
        responder(crear_agente(roto), "El pedido está en camino.")
    except ModelBehaviorError:
        print("Una salida sin resumen se rechaza, como debe ser")
    else:
        raise AssertionError("Se aceptó una salida a la que falta el resumen")

    print("Práctica 1 resuelta: la salida es un objeto que puedes usar")