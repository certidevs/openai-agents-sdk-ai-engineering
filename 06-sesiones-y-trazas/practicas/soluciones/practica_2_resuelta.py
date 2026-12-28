"""Solución de la práctica 2 del módulo 6: el tiempo de cada tramo.

    uv run python 06-sesiones-y-trazas/practicas/soluciones/practica_2_resuelta.py
"""

import csv
from datetime import datetime
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.decorators import tool
from agents.testing import ScriptedModel, assistant_message, function_call
from agents.tracing import TracingProcessor, set_trace_processors


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Consulta el estado de un pedido."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {fila['estado']}."
    return f"No existe el pedido {pedido_id}."


TRAMOS = [
    {
        "id": "t1",
        "parent_id": None,
        "started_at": "2026-01-01T10:00:00",
        "ended_at": "2026-01-01T10:00:08",
        "span_data": {"type": "custom", "name": "task"},
    },
    {
        "id": "t2",
        "parent_id": "t1",
        "started_at": "2026-01-01T10:00:01",
        "ended_at": "2026-01-01T10:00:07",
        "span_data": {"type": "agent", "name": "Devoluciones"},
    },
    {
        "id": "t3",
        "parent_id": "t2",
        "started_at": "2026-01-01T10:00:01",
        "ended_at": "2026-01-01T10:00:04",
        "span_data": {"type": "response", "name": "gpt-6-luna"},
    },
    {
        "id": "t4",
        "parent_id": "t2",
        "started_at": "2026-01-01T10:00:04",
        "ended_at": "2026-01-01T10:00:05",
        "span_data": {"type": "function", "name": "consultar_pedido"},
    },
    {
        "id": "t5",
        "parent_id": "t2",
        "started_at": "2026-01-01T10:00:05",
        "ended_at": "2026-01-01T10:00:07",
        "span_data": {"type": "response", "name": "gpt-6-luna"},
    },
]


def segundos(tramo: dict) -> float:
    """Cuánto tardó ese tramo, en segundos."""
    inicio = datetime.fromisoformat(tramo["started_at"])
    fin = datetime.fromisoformat(tramo["ended_at"])
    return (fin - inicio).total_seconds()


def tiempo_por_tipo(tramos: list[dict]) -> dict[str, float]:
    """Segundos sumados por tipo de tramo."""
    totales: dict[str, float] = {}
    for tramo in tramos:
        tipo = tramo["span_data"]["type"]
        totales[tipo] = totales.get(tipo, 0.0) + segundos(tramo)
    return totales


def nombre_de(tramo: dict) -> str:
    """El nombre del tramo, o su tipo si no lo tiene."""
    datos = tramo["span_data"]
    return datos.get("name") or datos.get("to_agent") or datos["type"]


def mas_lento(tramos: list[dict]) -> str:
    """El nombre del tramo que más tardó."""
    return nombre_de(max(tramos, key=segundos))


class Tramos(TracingProcessor):
    """Guarda cada tramo terminado, ya exportado."""

    def __init__(self) -> None:
        self.lista: list[dict] = []

    def on_trace_start(self, trace) -> None:
        self.lista = []

    def on_span_end(self, span) -> None:
        self.lista.append(span.export())

    def on_trace_end(self, trace) -> None:
        pass

    def on_span_start(self, span) -> None:
        pass

    def shutdown(self) -> None:
        pass

    def force_flush(self) -> None:
        pass


if __name__ == "__main__":
    assert segundos(TRAMOS[3]) == 1.0
    assert segundos(TRAMOS[0]) == 8.0

    por_tipo = tiempo_por_tipo(TRAMOS)
    assert por_tipo["function"] == 1.0
    assert por_tipo["response"] == 5.0
    assert por_tipo["custom"] == 8.0
    assert tiempo_por_tipo([]) == {}

    assert mas_lento(TRAMOS) == "task"
    assert mas_lento(TRAMOS[2:4]) == "gpt-6-luna"
    sin_nombre = [
        {
            "span_data": {"type": "custom"},
            "started_at": "2026-01-01T10:00:00",
            "ended_at": "2026-01-01T10:00:02",
        }
    ]
    assert mas_lento(sin_nombre) == "custom"

    procesador = Tramos()
    # Sustituye al envío por defecto: las trazas se registran y no se envían.
    set_trace_processors([procesador])
    agente = Agent(
        name="Devoluciones",
        instructions="Consulta el pedido y contesta.",
        model=ScriptedModel(
            [
                [function_call("consultar_pedido", {"pedido_id": "56128"}, call_id="c1")],
                [assistant_message("Está entregado.")],
            ]
        ),
        tools=[consultar_pedido],
    )
    Runner.run_sync(
        agente, "¿En qué estado está?", run_config=RunConfig(workflow_name='Práctica 2')
    )
    reales = procesador.lista
    assert any(t["span_data"]["type"] == "function" for t in reales)
    assert all(segundos(t) >= 0 for t in reales)
    assert tiempo_por_tipo(reales)["function"] >= 0
    print("Tramos reales guardados:", len(reales), "| el más lento:", mas_lento(reales))
    print("Práctica 2 resuelta")