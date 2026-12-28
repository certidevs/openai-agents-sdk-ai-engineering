import csv
from dataclasses import dataclass
from pathlib import Path

from agents import Agent, RunContextWrapper
from agents.decorators import tool
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()


@dataclass
class Cliente:
    id: str
    nombre: str
    pedidos: tuple[str, ...]


CUENTAS = {
    "token-de-ana": Cliente("ana", "Ana", ("56252",)),
    "token-de-luis": Cliente("luis", "Luis", ("56271",)),
}

NORMAS = Path("datos/politicas/envios.md").read_text(encoding="utf-8")


@tool
def mis_pedidos(contexto: RunContextWrapper[Cliente]) -> str:
    """Devuelve los pedidos del cliente que ha iniciado sesión."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        return "\n".join(
            f"Pedido {fila['pedido_id']}: {fila['estado']}, {fila['total']} €"
            for fila in csv.DictReader(fichero)
            if fila["pedido_id"] in contexto.context.pedidos
        )


agente = Agent[Cliente](
    name="Atencion",
    instructions=(
        "Eres el asistente de la tienda Brújula. Antes de contestar sobre un pedido, "
        "llama a mis_pedidos. Contesta en dos frases, salvo que pidan detalle, solo "
        "con esos datos y estas normas.\n\n" + NORMAS
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[mis_pedidos],
)
