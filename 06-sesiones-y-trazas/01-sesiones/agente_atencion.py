"""Las piezas que comparten los ejemplos de la lección: el asistente de Brújula.

Lee las normas de devoluciones y de envíos y las pone en las instrucciones, igual
que en la lección. `crear_agente` devuelve un `Agent` nuevo en cada llamada, así
cada ejemplo puede partir de unas instrucciones propias sin tocar este fichero.

Las dos frases de la charla son las del ejemplo: el cliente habla del cambio de
talla y después pregunta por el coste sin volver a nombrarlo.
"""

from pathlib import Path

from agents import Agent

from ajustes import elegir_modelo

NORMAS = "\n\n".join(
    Path(f"datos/politicas/{nombre}.md").read_text(encoding="utf-8")
    for nombre in ("devoluciones", "envios")
)
INSTRUCCIONES = (
    "Eres el asistente de la tienda Brújula. Contesta en una o dos frases, solo "
    "con las normas de abajo. Si no sabes a qué se refiere el cliente, "
    f"pregúntaselo.\n\n{NORMAS}"
)
PRIMERO = "Quiero cambiar de talla las botas del pedido 56128."
SEGUIMIENTO = "¿Y cuánto me cuesta?"
BASE = "conversaciones.db"


def crear_agente(instrucciones: str = INSTRUCCIONES, modelo=None) -> Agent:
    """Un agente nuevo con las normas de la tienda dentro de sus instrucciones."""
    return Agent(
        name="Atencion",
        instructions=instrucciones,
        model=modelo or elegir_modelo() or "gpt-6-luna",
    )