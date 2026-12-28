"""Solución de la práctica 1: montar el agente y comprobarlo sin gastar.

Ejecuta las mismas comprobaciones que `practica_1.py`, con las funciones hechas.

    uv run python 01-fundamentos/practicas/soluciones/practica_1_resuelta.py
"""

import sys
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

# La práctica y la solución comparten la política, las reglas y la herramienta.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from practica_1 import (  # noqa: E402
    PREGUNTA,
    REGLAS,
    RESPUESTA,
    consultar_pedido,
    leer_politica,
)


def instrucciones() -> str:
    return f"{REGLAS}\n\nPolítica de la tienda:\n{leer_politica()}"


def crear_agente(modelo: object) -> Agent:
    return Agent(
        name="Devoluciones",
        instructions=instrucciones(),
        model=modelo,
        tools=[consultar_pedido],
    )


def responder(agente: Agent, pregunta: str) -> str:
    resultado = Runner.run_sync(
        agente, pregunta, run_config=RunConfig(tracing_disabled=True)
    )
    return resultado.final_output


if __name__ == "__main__":
    agente = crear_agente("gpt-6-luna")
    assert agente.name == "Devoluciones", "El agente se llama Devoluciones"
    assert [h.name for h in agente.tools] == [
        "consultar_pedido"
    ], "Solo tiene la herramienta de lectura"
    assert "30 días naturales" in agente.instructions, (
        "Las instrucciones llevan la política entera"
    )
    assert agente.model == "gpt-6-luna", "Usa el modelo que le pasan"

    modelo = ScriptedModel([[assistant_message(RESPUESTA)]])
    assert responder(crear_agente(modelo), PREGUNTA) == RESPUESTA
    assert [h.name for h in modelo.last_call.tools] == ["consultar_pedido"], (
        "El modelo ve la misma herramienta"
    )
    print("Práctica 1 resuelta: el agente está montado y se comprueba sin gastar")