"""Leer la traza en orden y contrastarla con el fichero de pedidos.

Recorre los tramos en el orden en que empezaron. De cada llamada al modelo
imprime si las instrucciones llegaron completas y qué decidió; de cada
herramienta, qué le entró y qué devolvió. Después abre el CSV con el pedido por
el que preguntan y con el siguiente, para ver de dónde sale el dato raro.

El primer punto donde un dato deja de coincidir con la fuente es donde está el
fallo. Aquí es la herramienta: el modelo no tiene forma de notarlo.

Llama a la API dos veces y necesita la traza activada, así que no funciona con
un servidor local, que desactiva las trazas.

    uv run python 06-sesiones-y-trazas/04-depurar/leer_traza.py
"""

import asyncio
import csv

from agents import Runner, add_trace_processor
from agents.tracing import TracingProcessor

import consultas
from consultas import PEDIDOS, PREGUNTA, crear_agente


class Tramos(TracingProcessor):
    """Guarda en una lista cada tramo terminado, sin dejar de enviarlos."""

    def __init__(self) -> None:
        self.lista = []

    def on_trace_start(self, trace) -> None:
        self.lista = []

    def on_span_end(self, span) -> None:
        self.lista.append(span)

    def on_trace_end(self, trace) -> None:
        pass

    def on_span_start(self, span) -> None:
        pass

    def shutdown(self) -> None:
        pass

    def force_flush(self) -> None:
        pass


def leer(lista, instrucciones: str) -> None:
    """Imprime la traza en orden: instrucciones, decisiones y herramientas."""
    for tramo in sorted(lista, key=lambda t: t.started_at):
        datos = tramo.span_data
        if datos.type == "response":
            completas = datos.response.instructions == instrucciones
            print("MODELO | instrucciones completas:", completas)
            for paso in datos.response.output:
                if paso.type == "function_call":
                    print("    pide", paso.name, paso.arguments)
                elif paso.type == "message":
                    print("    contesta:", paso.content[0].text)
        elif datos.type == "function":
            print("HERRAMIENTA | recibe", datos.input, "y devuelve:")
            print("   ", datos.output)


def filas_del_csv() -> None:
    """Las dos filas que se comparan con lo que devolvió la herramienta."""
    with PEDIDOS.open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] in ("52878", "52879"):
                print(fila["pedido_id"], fila["estado"], fila["fecha"])


async def main() -> None:
    tramos = Tramos()
    add_trace_processor(tramos)
    agente = crear_agente()

    resultado = await Runner.run(agente, PREGUNTA)
    print("Respuesta:", resultado.final_output)
    print()
    leer(tramos.lista, consultas.INSTRUCCIONES)
    print()
    print("En el fichero consta:")
    filas_del_csv()


if __name__ == "__main__":
    asyncio.run(main())