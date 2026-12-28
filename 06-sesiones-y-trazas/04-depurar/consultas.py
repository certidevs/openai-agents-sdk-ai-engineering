"""Las piezas de la lección: la consulta de pedidos, con un fallo puesto a propósito.

El fallo es `DESFASE`, que hace que la herramienta busque el pedido siguiente al
que le piden. Vale 1 para reproducir el fallo y 0 cuando está arreglada: los
ejemplos lo cambian entre una ejecución y la siguiente, y solo eso, sin tocar
nada más. Así se comprueba la lección entera: la respuesta suena segura, el
fichero dice otra cosa y la traza enseña de dónde sale el dato.

`crear_agente` monta el agente de la lección con esas instrucciones y esa
herramienta.
"""

import csv
from pathlib import Path

from agents import Agent
from agents.decorators import tool

from ajustes import elegir_modelo

PEDIDOS = Path("datos/pedidos.csv")
DESFASE = 1  # el fallo: busca el pedido siguiente
PEDIDO = "52878"
PREGUNTA = f"¿En qué estado está el pedido {PEDIDO} y qué día lo compré?"
INSTRUCCIONES = (
    "Eres el agente de pedidos de la tienda Brújula. Consulta el pedido antes de "
    "decir su estado o su fecha. La fecha es la de compra, no la de entrega. "
    "Contesta en una frase y sin negritas."
)


def buscar_pedido(pedido_id: str) -> dict | None:
    """La fila del CSV de ese pedido, con el desfase puesto."""
    buscado = str(int(pedido_id) + DESFASE)
    with PEDIDOS.open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == buscado:
                return fila
    return None


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Consulta el estado y la fecha de compra de un pedido."""
    fila = buscar_pedido(pedido_id)
    if fila is None:
        return f"No existe el pedido {pedido_id}."
    return f"Pedido {pedido_id}: {fila['estado']}, comprado el {fila['fecha']}."


def crear_agente(modelo=None, instrucciones: str = INSTRUCCIONES) -> Agent:
    """El agente de la lección, con la herramienta que puede estar rota."""
    return Agent(
        name="Devoluciones",
        instructions=instrucciones,
        model=modelo or elegir_modelo() or "gpt-6-luna",
        tools=[consultar_pedido],
    )