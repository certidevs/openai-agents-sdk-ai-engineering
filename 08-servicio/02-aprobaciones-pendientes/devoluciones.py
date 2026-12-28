from agents import Agent, RunConfig
from agents.decorators import tool
from dotenv import load_dotenv

from ajustes import elegir_modelo
from almacen import conectar

load_dotenv()
VERSION = "devoluciones-1"
CONFIG = RunConfig(tracing_disabled=True)


@tool(needs_approval=True)
def reembolsar(pedido_id: str, importe: float) -> str:
    """Devuelve el dinero de un pedido."""
    db = conectar()
    with db:
        nuevo = db.execute(
            "INSERT OR IGNORE INTO reembolsos VALUES (?, ?, ?)",
            (f"{pedido_id}:{importe:.2f}", pedido_id, importe),
        ).rowcount
    db.close()
    return "Reembolso hecho." if nuevo else "Ese reembolso ya estaba hecho."


agente = Agent(
    name="Devoluciones",
    instructions=(
        "Cuando pidan devolver dinero, llama a reembolsar con el pedido y el importe "
        "exacto. No preguntes: la aprobación la pide el sistema. Después confirma en "
        "una frase lo que ha pasado."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[reembolsar],
)
