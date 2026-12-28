import csv
import textwrap
from pathlib import Path

from agents import Agent, RunConfig, Runner, function_tool, handoff
from agents.handoffs import HandoffInputData
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from ajustes import elegir_modelo

load_dotenv()
MODELO = elegir_modelo() or "gpt-6-luna"
CONFIG = RunConfig(tracing_disabled=True)
MODO = "Traspaso"
PREGUNTA = (
    "Soy Sofía. Quiero cambiar las zapatillas Ordesa del pedido 56128 "
    "por una talla 42. Necesito usarlas mañana. Si no llegan, prefiero devolverlas."
)


class Consulta(BaseModel):
    pedido_id: str = Field(description="Número del pedido que hay que consultar.")
    talla_solicitada: str = Field(description="Número de la talla, sin otros detalles.")


@function_tool
def consultar_pedido(pedido_id: str) -> str:
    """Busca el estado del pedido en pedidos.csv."""
    print(f"{MODO}, herramienta: consultar_pedido")
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {pedido['estado']}."
    return f"No existe el pedido {pedido_id}."


@function_tool
def consultar_politica() -> str:
    """Lee las reglas de cambio y devolución de Brújula."""
    print(f"{MODO}, herramienta: consultar_politica")
    return Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


historial_del_traspaso = []
resultados_internos = []


def observar_historial(datos: HandoffInputData) -> HandoffInputData:
    historial_del_traspaso.append(datos.input_history)
    return datos


def instrucciones_devoluciones(contexto, agente) -> str:
    return (
        "Eres el agente Devoluciones. Antes de responder, consulta el pedido y la "
        "política con las herramientas. No derives a otro agente ni prometas "
        "disponibilidad de tallas. Responde en español."
    )


async def guardar_resultado_interno(resultado) -> str:
    resultados_internos.append(resultado)
    return str(resultado.final_output)


def nombres_de_herramientas(resultado) -> list[str]:
    nombres = []
    for elemento in resultado.new_items:
        tipo = type(elemento).__name__
        if tipo == "ToolCallItem":
            nombres.append(elemento.tool_name)
        elif tipo == "HandoffCallItem":
            nombres.append(elemento.raw_item.name)
    return nombres


def tokens(resultados) -> tuple[int, int]:
    respuestas = [r for ejecucion in resultados for r in ejecucion.raw_responses]
    entrada = sum(r.usage.input_tokens for r in respuestas)
    salida = sum(r.usage.output_tokens for r in respuestas)
    return entrada, salida


devoluciones = Agent(
    name="Devoluciones",
    instructions=instrucciones_devoluciones,
    model=MODELO,
    tools=[consultar_pedido, consultar_politica],
)

con_traspaso = Agent(
    name="Recepcion",
    instructions="Deriva a Devoluciones los cambios de talla y las devoluciones.",
    model=MODELO,
    handoffs=[handoff(devoluciones, input_filter=observar_historial)],
)
resultado_traspaso = Runner.run_sync(
    con_traspaso, PREGUNTA, max_turns=5, run_config=CONFIG
)

MODO = "as_tool"
con_herramienta = Agent(
    name="Recepcion",
    instructions=(
        "Atiende al cliente y firma siempre la respuesta final. Para un cambio, "
        "consulta Devoluciones. Pasa el pedido y la talla solicitada. "
        "No copies otros detalles del mensaje. Responde en español."
    ),
    model=MODELO,
    tools=[
        devoluciones.as_tool(
            tool_name="consultar_devoluciones",
            tool_description="Consulta el pedido y las reglas para el cambio o devolución.",
            parameters=Consulta,
            include_input_schema=True,
            custom_output_extractor=guardar_resultado_interno,
        )
    ],
)
resultado_herramienta = Runner.run_sync(
    con_herramienta, PREGUNTA, max_turns=5, run_config=CONFIG
)

print("Traspaso, agente final:", resultado_traspaso.last_agent.name)
print("Traspaso, herramientas:", ", ".join(nombres_de_herramientas(resultado_traspaso)))
print("Traspaso, mensaje completo recibido:", PREGUNTA in str(historial_del_traspaso[0]))
print(
    "Traspaso, respuesta:",
    textwrap.shorten(str(resultado_traspaso.final_output), width=90),
)
entrada, salida = tokens([resultado_traspaso])
print(f"Traspaso, tokens: {entrada} entrada, {salida} salida")

print("as_tool, agente final:", resultado_herramienta.last_agent.name)
print(
    "as_tool, herramienta exterior:",
    ", ".join(nombres_de_herramientas(resultado_herramienta)),
)
print(
    "as_tool, campos enviados:",
    resultados_internos[0].context_wrapper.tool_input,
)
print(
    "Agente interno, herramientas:",
    ", ".join(nombres_de_herramientas(resultados_internos[0])),
)
print("as_tool, mensaje completo recibido:", PREGUNTA in str(resultados_internos[0].input))
print(
    "as_tool, respuesta:",
    textwrap.shorten(str(resultado_herramienta.final_output), width=90),
)
entrada, salida = tokens([resultado_herramienta, *resultados_internos])
print(f"as_tool, tokens totales: {entrada} entrada, {salida} salida")
