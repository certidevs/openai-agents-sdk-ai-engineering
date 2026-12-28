"""Práctica 1: dos especialistas a la vez.

La consulta del cliente toca dos areas y ninguna depende de la otra: cuánto
cuesta el envío y cuánto tarda el reembolso. Ejecutarlas una detrás de otra
duplica la espera. Te faltan dos piezas.

1. `crear_especialista(nombre, modelo)`: un `Agent` con ese nombre, unas
   instrucciones y el modelo que le pases.
2. `consultar_los_dos(agentes)`: ejecuta todas las preguntas a la vez con
   `asyncio.gather` y `Runner.run`, y devuelve un diccionario con una clave por
   nombre de especialista y su respuesta.

`Runner.run` es la versión asíncrona de `Runner.run_sync`. Dentro de
`asyncio.gather`, las dos ejecuciones van en paralelo.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 04-orquestacion/practicas/practica_1.py

Las comprobaciones usan modelos simulados, así que no gastan saldo, y miran que
las dos ejecuciones hayan pasado y que cada especialista se llamara una sola
vez. La solución está en `soluciones/practica_1_resuelta.py`.
"""

import asyncio

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

PREGUNTAS = {
    "Envios": "¿Cuánto cuesta el envío a Baleares?",
    "Devoluciones": "¿Cuánto tarda el reembolso?",
}
RESPUESTAS = {
    "Envios": "El envío a Baleares cuesta 9,90 €.",
    "Devoluciones": "El reembolso tarda 14 días desde que llega al almacén.",
}
CONFIG = RunConfig(tracing_disabled=True)


def crear_especialista(nombre: str, modelo: object) -> Agent:
    """Un especialista con su nombre y su modelo."""
    raise NotImplementedError("Falta escribir crear_especialista().")


async def consultar_los_dos(agentes: dict[str, Agent]) -> dict[str, str]:
    """Ejecuta todas las preguntas a la vez y devuelve una respuesta por nombre."""
    raise NotImplementedError("Falta escribir crear_especialista().")


def modelos_de_prueba() -> dict[str, ScriptedModel]:
    """Un modelo simulado por especialista. Ya está hecho."""
    return {
        nombre: ScriptedModel([[assistant_message(respuesta)]])
        for nombre, respuesta in RESPUESTAS.items()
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

    print("Práctica 1 superada: las dos consultas fueron en paralelo")
