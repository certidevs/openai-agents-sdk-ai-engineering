import csv
import textwrap
import time
from dataclasses import dataclass
from pathlib import Path

import soundfile as sf
from agents import RunContextWrapper
from agents.decorators import tool

INSTRUCCIONES = """Eres la atención al cliente de Brújula, tienda de material de montaña.
Hoy es viernes 2 de enero de 2026. Contesta el mensaje del buzón como si devolvieras la
llamada. Consulta el pedido antes de contestar y di solo lo que diga la consulta, sin
prometer fechas. Dos frases cortas, sin listas ni símbolos."""


@dataclass(frozen=True)
class ClienteVerificado:
    nombre: str


@tool
def consultar_pedido(contexto: RunContextWrapper[ClienteVerificado], numero: str) -> str:
    """Consulta un pedido y solo devuelve sus datos a la clienta verificada."""
    cifras = "".join(c for c in numero if c.isdigit())
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == cifras:
                if fila["cliente"] != contexto.context.nombre:
                    return f"El pedido {cifras} no está a nombre de quien llama."
                return f"Pedido {cifras}: {fila['estado']}, comprado el {fila['fecha']}."
    return "No existe ese pedido."


def leer_audio():
    return sf.read("datos/buzon/buzon-1.mp3", dtype="int16")


def resumir(texto):
    return textwrap.shorten(texto, 60, placeholder="...")


class Reloj:
    def __init__(self, mostrar=True, con_tiempo=True):
        self.cero = time.perf_counter()
        self.mostrar, self.con_tiempo = mostrar, con_tiempo

    def anotar(self, que):
        if self.mostrar:
            linea = f"{time.perf_counter() - self.cero:5.1f} s  {que}" if self.con_tiempo else que
            print(textwrap.fill(linea, 90, subsequent_indent=" " * 9))
