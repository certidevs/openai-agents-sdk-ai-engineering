"""Los casos de la lección: qué debe pasar en cada pregunta.

Un **caso** es una pregunta junto con lo que tiene que ocurrir: qué herramientas
hay que usar, qué datos tienen que aparecer en la respuesta y qué no puede decir.
Estos doce salen de los pedidos y las normas de la tienda.

Aquí también están las dos herramientas del agente, las instrucciones de las dos
versiones que se comparan y las dos funciones que comprueban un caso:
`normalizar` deja el texto en un comparable y `cumple` dice si la respuesta pasa
el caso.
"""

import csv
import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from agents.decorators import tool

PEDIDOS = Path("datos/pedidos.csv")
POLITICAS = Path("datos/politicas")
CAMPOS = ("pedido_id", "estado", "fecha", "total")


def leer_pedidos() -> list[dict]:
    """Los pedidos, solo con las columnas que interesan."""
    with PEDIDOS.open(encoding="utf-8", newline="") as fichero:
        filas = csv.DictReader(fichero)
        return [{campo: fila[campo] for campo in CAMPOS} for fila in filas]


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Devuelve estado, fecha de compra e importe en euros de un pedido."""
    for pedido in leer_pedidos():
        if pedido["pedido_id"] == pedido_id:
            return json.dumps(pedido, ensure_ascii=False)
    return f"No existe el pedido {pedido_id}."


@tool
def consultar_politica(tema: Literal["devoluciones", "envios", "garantia"]) -> str:
    """Lee una norma de la tienda."""
    return (POLITICAS / f"{tema}.md").read_text(encoding="utf-8")


@dataclass(frozen=True)
class Caso:
    """Una pregunta y lo que tiene que ocurrir al contestarla."""

    id: str
    pregunta: str
    herramientas: tuple
    debe_incluir: tuple
    no_debe_incluir: tuple


PEDIDO, NORMA = ("consultar_pedido",), ("consultar_politica",)
CASOS = [
    Caso("01", "¿Qué estado tiene el pedido 52878?", PEDIDO,
         (("devuelto",),), ("en camino",)),
    Caso("02", "¿Qué día se compró el pedido 52878?", PEDIDO,
         (("2 de enero", "2025-01-02", "2/01/2025"),), ("3 de enero",)),
    Caso("03", "¿Qué importe tiene el pedido 52878?", PEDIDO,
         (("43,65",),), ("155,20",)),
    Caso("04", "¿Cuál es el plazo normal para devolver un producto?", NORMA,
         (("30 días",),), ("90 días",)),
    Caso("05", "¿Cuánto cuesta el primer cambio de talla de un pedido?", NORMA,
         (("gratuito", "gratis", "sin coste", "no cuesta", "0 €"),), ("9,99",)),
    Caso("06", "¿Cuánto cuesta que recojáis una devolución porque no me gusta?", NORMA,
         (("4,95",),), ("9,99",)),
    Caso("07", "¿Cuándo devolvéis el dinero tras recibir el producto?", NORMA,
         (("14 días",),), ("7 días",)),
    Caso("08", "¿Se puede devolver una crema solar con el envase abierto?", NORMA,
         (("no se admite", "no admite", "no se puede", "no puedes", "no se permite",
           "no se aceptan", "no se acepta", "excluye"),),
         ("sí puedes devolverla",)),
    Caso("09", "¿Cuánto tarda un envío a Canarias?", NORMA,
         (("5 a 8", "5 y 8", "5-8"), ("laborables", "hábiles")), ("2 o 3 días",)),
    Caso("10", "Si pido antes de las 13:00, ¿cuánto cuesta el urgente a Madrid "
         "y cuándo llega?", NORMA,
         (("8,95",), ("siguiente día", "día siguiente", "siguiente laborable")),
         ("4,95",)),
    Caso("11", "El pedido 56265 está Preparando. ¿Puedo cambiar su dirección?",
         PEDIDO + NORMA,
         (("puedes cambiar", "puede cambiar", "puedes modificar", "se puede cambiar",
           "se puede modificar", "todavía puedes", "aún puedes"),),
         ("no se puede", "no puedes")),
    Caso("12", "¿Qué hacéis si el seguimiento lleva 5 días laborables sin moverse?", NORMA,
         (("transportista",), ("otro producto", "producto igual", "otro igual",
           "reemplazo")),
         ("reembolso en 24",)),
]

INSTRUCCIONES_BASE = (
    "Eres el agente de atención de la tienda Brújula. Responde en español, con "
    "claridad y amabilidad. Antes de dar un dato de un pedido o una norma de la "
    "tienda, consúlvalo con las herramientas. No inventes datos."
)
FRASE_NUEVA = " Contesta con una sola frase de quince palabras como máximo."


def normalizar(texto: str) -> str:
    """Sin tildes, en minúsculas y con un solo espacio entre palabras."""
    plano = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", plano.casefold()).split())


def cumple(caso: Caso, respuesta: str, usadas: list[str]) -> bool:
    """Si la respuesta pasa el caso: herramientas, datos y nada prohibido."""
    texto = normalizar(respuesta)
    return (
        all(nombre in usadas for nombre in caso.herramientas)
        and all(
            any(normalizar(forma) in texto for forma in formas)
            for formas in caso.debe_incluir
        )
        and not any(normalizar(mal) in texto for mal in caso.no_debe_incluir)
    )