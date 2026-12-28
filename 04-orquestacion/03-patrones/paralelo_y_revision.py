import asyncio
import csv
import textwrap
from pathlib import Path

from agents import Agent, RunConfig, Runner, function_tool
from dotenv import load_dotenv
from pydantic import BaseModel

from ajustes import elegir_modelo

load_dotenv()
MODELO = elegir_modelo() or "gpt-6-luna"
CONFIG = RunConfig(tracing_disabled=True)
MAX_REVISIONES = 2


@function_tool
def consultar_pedido(pedido_id: str) -> str:
    """Busca el pedido en el CSV de Brújula."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {pedido['estado']}."
    return f"No existe el pedido {pedido_id}."


@function_tool
def leer_politica_devoluciones() -> str:
    """Lee la política actual de devoluciones."""
    return Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


pedidos = Agent(
    name="Pedidos",
    instructions="Consulta el pedido solicitado y responde con su estado, sin inventar.",
    model=MODELO,
    tools=[consultar_pedido],
)
devoluciones = Agent(
    name="Devoluciones",
    instructions="Consulta la política y responde solo con reglas que aparezcan en ella.",
    model=MODELO,
    tools=[leer_politica_devoluciones],
)


class Revision(BaseModel):
    aprobado: bool
    comentario: str
    correccion: str


revisor = Agent(
    name="Revisor",
    instructions=(
        "Contrasta el borrador con la política que aparece en el mensaje. "
        "Apruébalo si sus afirmaciones están respaldadas. Si hay un error, "
        "recházalo y devuelve una corrección breve y fiel a la política."
    ),
    model=MODELO,
    output_type=Revision,
)


async def principal() -> None:
    resultado_pedido, resultado_devolucion = await asyncio.gather(
        Runner.run(pedidos, "¿En qué estado está el pedido 56128?", run_config=CONFIG),
        Runner.run(
            devoluciones,
            "¿Cuánto tiempo tengo para devolver un artículo?",
            run_config=CONFIG,
        ),
    )
    print("Pedidos:", textwrap.shorten(str(resultado_pedido.final_output), width=72))
    print(
        "Devoluciones:",
        textwrap.shorten(str(resultado_devolucion.final_output), width=72),
    )
    print("Paralelo: dos tareas independientes completadas")
    print()

    politica = Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")
    borrador = str(resultado_devolucion.final_output)
    aprobado = False
    vueltas = 0
    for vueltas in range(1, MAX_REVISIONES + 1):
        entrada = f"POLÍTICA:\n{politica}\n\nBORRADOR:\n{borrador}"
        revision = await Runner.run(revisor, entrada, run_config=CONFIG)
        aprobado = revision.final_output.aprobado
        if aprobado:
            break
        borrador = revision.final_output.correccion
    estado = "aprobado" if aprobado else "escalar, no aprobado"
    print(f"Revisor: {estado} en {vueltas}/{MAX_REVISIONES} rondas")


asyncio.run(principal())
