import csv
from pathlib import Path

from agents import Agent
from agents.decorators import tool
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
DEVOLUCIONES: list[tuple[str, float, str]] = []


def leer_pedido(pedido_id: str) -> dict[str, str]:
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == pedido_id:
                return fila
    return {}


def leer_lineas(pedido_id: str) -> list[dict[str, str]]:
    with Path("datos/lineas_pedido.csv").open(encoding="utf-8", newline="") as fichero:
        return [
            fila
            for fila in csv.DictReader(fichero)
            if fila["pedido_id"] == pedido_id
        ]


@tool(needs_approval=True)
def registrar_devolucion(pedido_id: str, importe: float, motivo: str) -> str:
    """Registra una devolución de dinero tras aprobación humana."""
    DEVOLUCIONES.append((pedido_id, importe, motivo))
    return f"Devolución de {importe:.2f} € registrada para {pedido_id}."


agente = Agent(
    name="Devoluciones",
    instructions=(
        "Usa registrar_devolucion cuando pidan devolver dinero. Copia el "
        "motivo del usuario en una frase natural, sin punto y coma. Si la "
        "solicitud se rechaza, aclara que no se ha registrado. Responde "
        "brevemente."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[registrar_devolucion],
)
