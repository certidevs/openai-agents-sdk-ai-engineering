"""Práctica 2: un lote de clasificaciones y su control de calidad.

Clasificar un mensaje es una cosa; clasificar cuarenta y saber cuáles faltan o
se repiten, otra. El contrato del lote ya está escrito y el guion del modelo
también. Te faltan tres piezas.

1. `crear_agente(modelo)`: un `Agent` con `output_type=Lote`.
2. `ids_faltantes(lote, esperados)`: la lista ordenada de los identificadores
   que no aparecen en el lote.
3. `duplicados(lote)`: la lista ordenada de los identificadores que aparecen
   más de una vez.

Con el guion de las pruebas hay cuatro mensajes esperados y el lote trae el 101
dos veces y el 102. Falta el 103 y el 104.

Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde la
carpeta del repositorio:

    uv run python 02-agentes/practicas/practica_2.py

No gasta saldo: el modelo es simulado. La solución está en
`soluciones/practica_2_resuelta.py`.
"""

from typing import Literal

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message
from pydantic import BaseModel

ESPERADOS = [101, 102, 103, 104]
LOTE_ESPERADO = (
    '{"tickets":['
    '{"mensaje_id":101,"categoria":"envio","urgencia":"alta"},'
    '{"mensaje_id":102,"categoria":"cobro","urgencia":"alta"},'
    '{"mensaje_id":101,"categoria":"producto","urgencia":"normal"}'
    "]}"
)


class Ticket(BaseModel):
    """Un mensaje clasificado. Ya está escrito."""

    mensaje_id: int
    categoria: Literal["envio", "devolucion", "garantia", "producto", "cobro"]
    urgencia: Literal["alta", "normal"]


class Lote(BaseModel):
    """La salida del agente: una lista de tickets. Ya está escrito."""

    tickets: list[Ticket]


def crear_agente(modelo: object) -> Agent:
    """El clasificador de lotes, con su contrato de salida."""
    raise NotImplementedError("Falta escribir crear_agente().")


def responder(modelo: ScriptedModel) -> Lote:
    """Ejecuta una pasada con ese modelo y devuelve el lote validado."""
    raise NotImplementedError("Falta escribir responder().")


def ids_faltantes(lote: Lote, esperados: list[int]) -> list[int]:
    """Los identificadores esperados que no aparecen en el lote."""
    raise NotImplementedError("Falta escribir ids_faltantes().")


def duplicados(lote: Lote) -> list[int]:
    """Los identificadores que aparecen más de una vez, ordenados."""
    raise NotImplementedError("Falta escribir duplicados().")


if __name__ == "__main__":
    modelo = ScriptedModel([[assistant_message(LOTE_ESPERADO)]])
    lote = responder(modelo)
    assert isinstance(lote, Lote), "La salida es un lote validado"
    assert len(lote.tickets) == 3

    assert ids_faltantes(lote, ESPERADOS) == [103, 104], (
        "Faltan dos mensajes del lote"
    )
    assert duplicados(lote) == [101], "El 101 viene dos veces"
    assert ids_faltantes(lote, [t.mensaje_id for t in lote.tickets]) == [], (
        "Con lo que hay en el lote no falta ninguno"
    )

    print("Práctica 2 superada: el lote se puede comprobar antes de usarlo")
