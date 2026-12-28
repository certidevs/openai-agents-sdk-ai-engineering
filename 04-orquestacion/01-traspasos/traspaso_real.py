import csv
import textwrap
from pathlib import Path

from agents import Agent, RunConfig, Runner, SQLiteSession, handoff
from agents.decorators import tool
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from ajustes import elegir_modelo

load_dotenv()


class Motivo(BaseModel):
    motivo: str = Field(description="Motivo del traspaso en ocho palabras como máximo.")


def registrar_motivo(_contexto, datos: Motivo) -> None:
    print("Motivo validado:", datos.motivo)


def mostrar_recorrido(etiqueta: str, resultado) -> None:
    herramientas = []
    for elemento in resultado.new_items:
        tipo = type(elemento).__name__
        if tipo == "HandoffCallItem":
            herramientas.append(elemento.raw_item.name)
        elif tipo == "ToolCallItem":
            herramientas.append(elemento.tool_name)
    entrada = sum(respuesta.usage.input_tokens for respuesta in resultado.raw_responses)
    salida = sum(respuesta.usage.output_tokens for respuesta in resultado.raw_responses)
    print(f"{etiqueta} agente final:", resultado.last_agent.name)
    print("Herramientas:", ", ".join(herramientas))
    print()
    print(f"Tokens: {entrada} entrada, {salida} salida")
    print("Respuesta:", textwrap.shorten(str(resultado.final_output), width=96))


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Lee el estado del pedido en pedidos.csv."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {pedido['estado']}."
    return f"No existe el pedido {pedido_id}."


@tool
def consultar_politica() -> str:
    """Lee la política real de devoluciones de Brújula."""
    return Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


devoluciones = Agent(
    name="Devoluciones",
    instructions=(
        "Atiende cambios y devoluciones. Consulta el pedido y la política "
        "antes de contestar. No prometas que haya una talla disponible. "
        "Responde en español, en tres frases como máximo."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[consultar_pedido, consultar_politica],
)
recepcion = Agent(
    name="Recepcion",
    instructions=(
        "Deriva a Devoluciones las preguntas sobre cambios o devoluciones. "
        "No contestes por el especialista."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    handoffs=[
        handoff(
            devoluciones,
            input_type=Motivo,
            on_handoff=registrar_motivo,
        )
    ],
)
config = RunConfig(tracing_disabled=True)
sesion = SQLiteSession("pedido-56128", "sesiones.sqlite3")

primero = Runner.run_sync(
    recepcion,
    "Quiero cambiar las zapatillas Ordesa del pedido 56128 por una talla 42.",
    session=sesion,
    max_turns=5,
    run_config=config,
)
mostrar_recorrido("Primer turno", primero)

segundo = Runner.run_sync(
    primero.last_agent,
    "¿Cuánto tiempo tengo para hacer ese cambio?",
    session=sesion,
    max_turns=5,
    run_config=config,
)
mostrar_recorrido("Siguiente turno", segundo)
print("Agentes de los dos turnos:", primero.last_agent.name, "y", segundo.last_agent.name)
