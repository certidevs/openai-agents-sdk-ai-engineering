"""Práctica 1: una salida que la aplicación puede usar.

La tienda quiere que cada mensaje salga de tu agente como un objeto, no como un
texto que hay que interpretar. El contrato ya está escrito (`Ticket`) y la
respuesta del modelo la pones tú en el guion de las pruebas. Te faltan tres
piezas.

1. `crear_agente(modelo)`: un `Agent` con nombre "Clasificador", unas
   instrucciones que pidan la categoría y la urgencia, y `output_type=Ticket`.
2. `responder(agente, mensaje)`: ejecuta con `Runner.run_sync`, trazas
   desactivadas, y devuelve el resultado entero.
3. `leer_ticket(resultado)`: devuelve la categoría y la urgencia de la salida,
   en una tupla.

Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde la
carpeta del repositorio:

    uv run python 02-agentes/practicas/practica_1.py

La última comprobación es la importante: una salida a la que le falta un campo
tiene que rechazar la ejecución, no colarse en tu aplicación. La solución está
en `soluciones/practica_1_resuelta.py`.
"""

from typing import Literal

from agents import Agent, RunConfig, Runner
from agents.exceptions import ModelBehaviorError
from agents.testing import ScriptedModel, assistant_message
from pydantic import BaseModel, Field

INSTRUCCIONES = (
    "Clasificas mensajes de la tienda Brújula. Devuelve la categoría y la "
    "urgencia, y resume el mensaje en una frase sin añadir hechos."
)
COMPLETO = (
    '{"categoria":"devolucion","urgencia":"normal",'
    '"resumen":"Quiere cambiar la talla de unas zapatillas."}'
)
INCOMPLETO = '{"categoria":"envio","urgencia":"normal"}'


class Ticket(BaseModel):
    """El contrato de salida. Ya está escrito."""

    categoria: Literal["envio", "devolucion", "garantia", "producto", "cobro"]
    urgencia: Literal["alta", "normal"]
    resumen: str = Field(description="Resumen breve, sin añadir hechos.")


def crear_agente(modelo: object) -> Agent:
    """El clasificador, con su contrato de salida."""
    raise NotImplementedError("Falta escribir crear_agente().")


def responder(agente: Agent, mensaje: str):
    """Ejecuta un mensaje y devuelve el resultado entero."""
    raise NotImplementedError("Falta escribir responder().")


def leer_ticket(resultado) -> tuple[str, str]:
    """La categoría y la urgencia de la salida, en una tupla."""
    raise NotImplementedError("Falta escribir leer_ticket().")


if __name__ == "__main__":
    agente = crear_agente("gpt-6-luna")
    assert agente.output_type is Ticket, "El contrato es Ticket"

    modelo = ScriptedModel([[assistant_message(COMPLETO)]])
    resultado = responder(crear_agente(modelo), "Quiero cambiar la talla.")
    assert isinstance(resultado.final_output, Ticket)
    assert leer_ticket(resultado) == ("devolucion", "normal")

    roto = ScriptedModel([[assistant_message(INCOMPLETO)]])
    try:
        responder(crear_agente(roto), "El pedido está en camino.")
    except ModelBehaviorError:
        print("Una salida sin resumen se rechaza, como debe ser")
    else:
        raise AssertionError("Se aceptó una salida a la que falta el resumen")

    print("Práctica 1 superada: la salida es un objeto que puedes usar")
