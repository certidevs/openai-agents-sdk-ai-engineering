"""El revisor de la lección: un segundo modelo con las fuentes delante.

La regla en código no sabe si la respuesta añade algo que la tienda nunca ha dicho
o si se deja una condición. Este agente la mira. `output_type` le obliga a
contestar con esa forma, y las instrucciones le dicen que no valore el estilo ni
la longitud.

Necesita tener delante las mismas fuentes que el agente: si le das un resumen,
rechazará respuestas correctas solo porque les falta a él el dato. Usa un modelo
más caro, así que de todo lo que se ejecuta en la lección es lo que más gasta.
"""

from pathlib import Path

from agents import Agent
from pydantic import BaseModel

from casos import POLITICAS

TEMAS = ("devoluciones", "envios", "garantia")
NORMAS = {tema: (POLITICAS / f"{tema}.md").read_text(encoding="utf-8") for tema in TEMAS}


class Veredicto(BaseModel):
    """Lo que el revisor dice de una respuesta."""

    version: str
    repeticion: int
    adecuada: bool
    motivo: str


class Revision(BaseModel):
    """Un lote de respuestas revisadas."""

    veredictos: list[Veredicto]


INSTRUCCIONES_REVISOR = (
    "Revisas respuestas del asistente de Brújula, una tienda de material de "
    "montaña. Las normas y los pedidos son lo único cierto sobre la tienda. Una "
    "respuesta es adecuada si contesta todo lo que se pregunta, no afirma nada "
    "que las fuentes no digan y no omite una condición que cambie lo que tiene "
    "que hacer el cliente. No valores el estilo ni la longitud. Da un veredicto "
    "por respuesta y un motivo de una frase."
)


def crear_revisor(modelo: str = "gpt-6.2-sol") -> Agent:
    """El agente revisor, que contesta siempre con una `Revision`."""
    return Agent(
        name="Revisor",
        model=modelo,
        output_type=Revision,
        instructions=INSTRUCCIONES_REVISOR,
    )