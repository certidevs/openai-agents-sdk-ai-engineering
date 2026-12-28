"""Solución de la práctica 2: un lote de clasificaciones y su control.

Ejecuta las mismas comprobaciones que `practica_2.py`, con las funciones hechas.

    uv run python 02-agentes/practicas/soluciones/practica_2_resuelta.py
"""

import sys
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

# La práctica y la solución comparten el contrato y el guion del modelo.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from practica_2 import (  # noqa: E402
    ESPERADOS,
    LOTE_ESPERADO,
    Lote,
)


def crear_agente(modelo: object) -> Agent:
    return Agent(
        name="Clasificador",
        instructions=(
            "Clasifica cada mensaje y devuelve un ticket por mensaje, en el "
            "mismo orden y sin repetir identificadores."
        ),
        model=modelo,
        output_type=Lote,
    )


def responder(modelo: ScriptedModel) -> Lote:
    resultado = Runner.run_sync(
        crear_agente(modelo),
        "Clasifica los cuatro mensajes.",
        run_config=RunConfig(tracing_disabled=True),
    )
    return resultado.final_output


def ids_faltantes(lote: Lote, esperados: list[int]) -> list[int]:
    vistos = {ticket.mensaje_id for ticket in lote.tickets}
    return sorted(identificador for identificador in esperados if identificador not in vistos)


def duplicados(lote: Lote) -> list[int]:
    vistos: set[int] = set()
    repetidos: set[int] = set()
    for ticket in lote.tickets:
        if ticket.mensaje_id in vistos:
            repetidos.add(ticket.mensaje_id)
        vistos.add(ticket.mensaje_id)
    return sorted(repetidos)


if __name__ == "__main__":
    modelo = ScriptedModel([[assistant_message(LOTE_ESPERADO)]])
    lote = responder(modelo)
    assert isinstance(lote, Lote), "La salida es un lote validado"
    assert len(lote.tickets) == 3

    assert ids_faltantes(lote, ESPERADOS) == [103, 104], (
        "Faltan dos mensajes del lote"
    )
    assert duplicados(lote) == [101], "El 101 viene dos veces"
    assert ids_faltantes(lote, [t.mensaje_id for t in lote.tickets]) == [], (
        "Con lo que hay en el lote no falta ninguno"
    )

    print("Práctica 2 resuelta: el lote se puede comprobar antes de usarlo")