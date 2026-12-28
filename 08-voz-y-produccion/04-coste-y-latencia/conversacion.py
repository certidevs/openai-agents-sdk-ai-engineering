import csv
import json
from pathlib import Path
from uuid import uuid4

from agents import Agent, ModelSettings, SQLiteSession
from agents.decorators import tool
from openai.types.shared import Reasoning

PREGUNTA = "Soy Sofía García, de Zaragoza. ¿Cómo va mi último pedido?"
INSTRUCCIONES = "Eres la atención al cliente de Brújula. Contesta en dos frases."


def filas():
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        return list(csv.DictReader(fichero))


@tool
def buscar_pedidos() -> str:
    """Busca en los pedidos de la tienda para encontrar el del cliente."""
    return "\n".join(",".join(f.values()) for f in filas()[-1000:])


@tool
def pedidos_de(cliente: str) -> str:
    """Los tres últimos pedidos de un cliente, por su nombre completo."""
    suyos = [f for f in filas() if f["cliente"] == cliente][-3:]
    return "\n".join(",".join(f.values()) for f in suyos) or "No hay pedidos suyos."


async def conversacion_larga():
    """Una sesión con los 30 mensajes de un chat anterior."""
    sesion = SQLiteSession(f"cliente-{uuid4().hex[:8]}")
    chat = json.loads(Path("datos/chat_largo.json").read_text(encoding="utf-8"))
    await sesion.add_items(chat)
    return sesion


def agente(herramienta, esfuerzo=None):
    ajustes = ModelSettings()
    if esfuerzo:
        ajustes = ModelSettings(reasoning=Reasoning(effort=esfuerzo))
    return Agent(
        name="Atencion",
        instructions=INSTRUCCIONES,
        model="gpt-6-luna",
        tools=[herramienta],
        model_settings=ajustes,
    )
