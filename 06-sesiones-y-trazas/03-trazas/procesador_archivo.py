"""Un procesador de trazas que guarda cada tramo y lo dibuja como un árbol.

Lévalo a tu proyecto: un **procesador de trazas** es una clase a la que el SDK
avisa cuando empieza y termina cada traza y cada tramo. Este escribe cada tramo
terminado en una línea de un JSONL y se queda con la traza y sus tramos en
memoria, para poder leerlos desde tu programa. `add_trace_processor` lo suma al
envío a OpenAI; `set_trace_processors` lo sustituiría.

Junto a la clase hay dos funciones de lectura que usan los ejemplos:

- `dibujar(tramos)`: el árbol con el tipo, el nombre y los segundos de cada tramo.
- `datos_de(tramos, tipo, nombre)`: el primer tramo de ese tipo que aparece.

`export()` devuelve lo que se envía a OpenAI, así que lo que guarda este
procesador son datos de tus clientes: trátalo como una base de datos más.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

from agents.tracing import TracingProcessor


class ArchivoTrazas(TracingProcessor):
    """Guarda cada tramo terminado en un JSONL y se queda con el árbol."""

    def __init__(self, ruta: str | Path):
        self.ruta = Path(ruta)
        self.traza: dict[str, Any] = {}
        self.tramos: list[dict[str, Any]] = []

    def on_trace_start(self, trace) -> None:
        self.traza = trace.export()
        self.tramos = []
        self.ruta.write_text("", encoding="utf-8")

    def on_span_end(self, span) -> None:
        registro = span.export()
        # La entrada completa no viene en export(): se lee del tramo en vivo.
        if span.span_data.type == "response":
            registro["span_data"]["input"] = span.span_data.input
        self.tramos.append(registro)
        with self.ruta.open("a", encoding="utf-8") as fichero:
            fichero.write(json.dumps(registro, ensure_ascii=False) + "\n")

    def on_trace_end(self, trace) -> None:
        pass

    def on_span_start(self, span) -> None:
        pass

    def shutdown(self) -> None:
        pass

    def force_flush(self) -> None:
        pass


def etiqueta(registro: dict[str, Any]) -> str:
    """Una línea con el tipo, el nombre y los segundos del tramo."""
    datos = registro["span_data"]
    nombre = datos.get("name") or datos.get("to_agent") or ""
    inicio = datetime.fromisoformat(registro["started_at"])
    fin = datetime.fromisoformat(registro["ended_at"])
    return f"{datos['type']} {nombre} ({(fin - inicio).total_seconds():.1f} s)"


def dibujar(tramos: list[dict[str, Any]], padre: str | None = None, nivel: int = 0) -> None:
    """Imprime los tramos como un árbol, en el orden en que empezaron."""
    for tramo in sorted(tramos, key=lambda t: t["started_at"]):
        if tramo["parent_id"] == padre:
            print("    " * nivel + etiqueta(tramo))
            dibujar(tramos, tramo["id"], nivel + 1)


def datos_de(
    tramos: list[dict[str, Any]], tipo: str, nombre: str | None = None
) -> dict[str, Any] | None:
    """El primer tramo de ese tipo; si viene un nombre, solo el que lo tenga."""
    for tramo in tramos:
        datos = tramo["span_data"]
        if datos["type"] == tipo and nombre in (None, datos.get("name")):
            return datos
    return None