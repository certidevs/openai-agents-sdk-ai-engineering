"""Solución de la práctica 2: cortar un ciclo de traspasos.

Ejecuta las mismas comprobaciones que `practica_2.py`, con las funciones hechas.

    uv run python 04-orquestacion/practicas/soluciones/practica_2_resuelta.py
"""

import sys
from pathlib import Path

from agents import Runner
from agents.exceptions import MaxTurnsExceeded

# La práctica y la solución comparten el par de agentes simulados.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from practica_2 import CONFIG, PREGUNTA, pares_en_ciclo  # noqa: E402


def ejecutar_con_limite(limite: int) -> tuple[int, str]:
    try:
        resultado = Runner.run_sync(
            pares_en_ciclo(), PREGUNTA, max_turns=limite, run_config=CONFIG
        )
    except MaxTurnsExceeded as error:
        datos = error.run_data
        return len(datos.raw_responses), datos.last_agent.name
    return len(resultado.raw_responses), resultado.last_agent.name


if __name__ == "__main__":
    assert ejecutar_con_limite(3) == (3, "Devoluciones"), (
        "Con tres turnos se para en Devoluciones"
    )
    assert ejecutar_con_limite(2) == (2, "Recepcion"), (
        "Con dos turnos se para en Recepcion"
    )
    print("Práctica 2 resuelta: el ciclo se corta y se sabe dónde quedó")