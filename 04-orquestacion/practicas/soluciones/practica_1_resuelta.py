"""Solución de la práctica 1: dos especialistas a la vez.

Ejecuta las mismas comprobaciones que `practica_1.py`, con las funciones hechas.

    uv run python 04-orquestacion/practicas/soluciones/practica_1_resuelta.py
"""

import asyncio
import sys
from pathlib import Path

from agents import Agent, Runner

# La práctica y la solución comparten las preguntas y los modelos simulados.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from practica_1 import CONFIG, PREGUNTAS, RESPUESTAS, modelos_de_prueba  # noqa: E402


def crear_especialista(nombre: str, modelo: object) -> Agent:
    return Agent(
        name=nombre,
        instructions=(
            f"Eres el especialista {nombre} de la tienda Brújula. Responde en "
            "español, en una frase y con los datos que tengas."
        ),
        model=modelo,
    )


async def consultar_los_dos(agentes: dict[str, Agent]) -> dict[str, str]:
    preguntas = {nombre: PREGUNTAS[nombre] for nombre in agentes}
    ejecuciones = await asyncio.gather(
        *(
            Runner.run(agente, preguntas[nombre], run_config=CONFIG)
            for nombre, agente in agentes.items()
        )
    )
    return {
        nombre: str(ejecucion.final_output)
        for nombre, ejecucion in zip(agentes, ejecuciones)
    }


if __name__ == "__main__":
    modelos = modelos_de_prueba()
    agentes = {
        nombre: crear_especialista(nombre, modelo)
        for nombre, modelo in modelos.items()
    }
    assert set(agentes) == set(RESPUESTAS), "Un agente por especialista"

    respuestas = asyncio.run(consultar_los_dos(agentes))
    assert respuestas == RESPUESTAS, "Cada respuesta va con su especialista"

    for nombre, modelo in modelos.items():
        assert len(modelo.calls) == 1, f"{nombre} se llamó una sola vez"

    print("Práctica 1 resuelta: las dos consultas fueron en paralelo")