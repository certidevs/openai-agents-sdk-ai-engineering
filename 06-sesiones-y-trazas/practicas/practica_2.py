"""Práctica 2: dónde se va el tiempo de una ejecución.

Un agente puede tardar ocho segundos y estar todo el tiempo en un sitio: las
llamadas al modelo, una herramienta lenta, el traspaso. La traza lo dice, pero
enseña un árbol con una línea por tramo y ni suma ni ordena. Esta práctica escribe
las cuentas que convierten ese árbol en una respuesta: cuánto se tardó, en qué se
fue y qué tramo manda.

Te faltan tres piezas:

1. `segundos(tramo)`: la duración del tramo en segundos, con `started_at` y
   `ended_at`, que vienen en ISO y hay que pasar a `datetime`.
2. `tiempo_por_tipo(tramos)`: un diccionario con la suma de segundos por tipo de
   tramo (`response`, `function`, `custom`, ...).
3. `mas_lento(tramos)`: el nombre del tramo que más tardó, con el nombre de la
   herramienta o del agente cuando lo tenga, o el tipo si no lo tiene.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 06-sesiones-y-trazas/practicas/practica_2.py

Las comprobaciones de abajo usan tramos escritos a mano, así que no gastan saldo,
y al final ejecutan una con `ScriptedModel` para ver que las cuentas también van
con los tramos de verdad. La solución está en `soluciones/practica_2_resuelta.py`.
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
    """Consulta el estado de un pedido. Ya está hecho."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {fila['estado']}."
    return f"No existe el pedido {pedido_id}."

# Cinco tramos escritos a mano: la ejecución entera, dos vueltas del agente, una
# llamada al modelo y una herramienta.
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
    raise NotImplementedError("Falta escribir segundos().")


def tiempo_por_tipo(tramos: list[dict]) -> dict[str, float]:
    """Segundos sumados por tipo de tramo."""
    raise NotImplementedError("Falta escribir tiempo_por_tipo().")


def mas_lento(tramos: list[dict]) -> str:
    """El nombre del tramo que más tardó."""
    raise NotImplementedError("Falta escribir mas_lento().")


class Tramos(TracingProcessor):
    """Guarda cada tramo terminado, ya exportado. Ya está hecho."""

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
    assert por_tipo["function"] == 1.0, por_tipo
    assert por_tipo["response"] == 5.0, por_tipo
    assert por_tipo["custom"] == 8.0, por_tipo
    assert tiempo_por_tipo([]) == {}

    assert mas_lento(TRAMOS) == "task"
    assert mas_lento(TRAMOS[2:4]) == "gpt-6-luna"
    # Un tramo sin nombre se nombra por su tipo.
    sin_nombre = [{"span_data": {"type": "custom"}, "started_at": "2026-01-01T10:00:00",
                   "ended_at": "2026-01-01T10:00:02"}]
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
        agente, "¿En qué estado está?", run_config=RunConfig(workflow_name="Práctica 2")
    )
    reales = procesador.lista
    assert any(t["span_data"]["type"] == "function" for t in reales), reales
    assert all(segundos(t) >= 0 for t in reales)
    assert tiempo_por_tipo(reales)["function"] >= 0
    print("Tramos reales guardados:", len(reales), "| el más lento:", mas_lento(reales))
    print("Práctica 2 superada: el tiempo de cada tramo se puede sumar")