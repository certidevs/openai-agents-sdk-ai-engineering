"""Las piezas que comparten los ejemplos: dos herramientas y dos agentes.

`Atencion` no contesta las devoluciones: las pasa al agente `Devoluciones`, que
consulta el pedido y las normas antes de hablar. Así la ejecución tiene un
traspaso y dos herramientas, que es lo que hace interesante mirar su traza.

Los ejemplos se ejecutan desde la raíz del repositorio, así que leen `datos/`.
"""

import csv
from pathlib import Path

from agents import Agent
from agents.decorators import tool

from ajustes import elegir_modelo

MODELO = elegir_modelo() or "gpt-6-luna"
PREGUNTA = "Quiero devolver algo del pedido 56128. ¿Hasta cuándo puedo y qué me cuesta?"


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Consulta el estado, la fecha de compra y el importe de un pedido."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == pedido_id:
                return (
                    f"Pedido {pedido_id}: {fila['estado']}, "
                    f"comprado el {fila['fecha']}, {fila['total']} euros."
                )
    return f"No existe el pedido {pedido_id}."


@tool
def consultar_politica_devoluciones() -> str:
    """Lee las normas de devoluciones de la tienda."""
    return Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


def crear_agentes(modelo=None):
    """El agente que recibe y el de devoluciones al que traspasa."""
    modelo_real = modelo or MODELO
    devoluciones = Agent(
        name="Devoluciones",
        instructions=(
            "Antes de contestar, consulta el pedido y las normas de devoluciones. "
            "La fecha del pedido es la de compra, no la de entrega. "
            "Contesta en dos frases y sin negritas."
        ),
        model=modelo_real,
        tools=[consultar_pedido, consultar_politica_devoluciones],
    )
    recepcion = Agent(
        name="Atencion",
        instructions="Pasa a Devoluciones las preguntas sobre cambios o devoluciones.",
        model=modelo_real,
        handoffs=[devoluciones],
    )
    return recepcion, devoluciones