"""Solución de la práctica 2: leer lo que pasó en una ejecución.

Ejecuta las mismas comprobaciones que `practica_2.py`, con las funciones hechas.

    uv run python 01-fundamentos/practicas/soluciones/practica_2_resuelta.py
"""

import sys
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.exceptions import MaxTurnsExceeded

# La práctica y la solución comparten el agente de prueba y su modelo simulado.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from practica_2 import (  # noqa: E402
    ESTADO,
    PREGUNTA,
    crear_agente,
    modelo_simulado,
)


def responder(agente: Agent, pregunta: str, max_turns: int):
    return Runner.run_sync(
        agente,
        pregunta,
        max_turns=max_turns,
        run_config=RunConfig(tracing_disabled=True),
    )


def recorrido(resultado) -> list[str]:
    return [type(elemento).__name__ for elemento in resultado.new_items]


def salidas_herramienta(resultado) -> list[str]:
    return [
        elemento.output
        for elemento in resultado.new_items
        if type(elemento).__name__ == "ToolCallOutputItem"
    ]


def turnos(resultado) -> int:
    return len(resultado.raw_responses)


if __name__ == "__main__":
    resultado = responder(crear_agente(modelo_simulado()), PREGUNTA, max_turns=3)
    assert resultado.final_output == ESTADO
    assert recorrido(resultado) == [
        "ToolCallItem",
        "ToolCallOutputItem",
        "MessageOutputItem",
    ], "Ese es el recorrido de una ejecución con una herramienta"
    assert salidas_herramienta(resultado) == [ESTADO]
    assert turnos(resultado) == 2, "Una llamada para decidir y otra para responder"

    try:
        responder(crear_agente(modelo_simulado()), PREGUNTA, max_turns=1)
    except MaxTurnsExceeded:
        print("Con max_turns=1 la ejecución se para, como debe ser")
    else:
        raise AssertionError("Con un turno no habría tiempo de llamar a la herramienta")

    print("Práctica 2 resuelta: el rastro de la ejecución se puede leer")