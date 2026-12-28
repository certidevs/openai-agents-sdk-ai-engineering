"""Práctica 3: la regla de un caso, escrita por ti.

Para saber si un cambio mejora un agente hace falta una regla en código que diga
si una respuesta pasa el caso. La de la lección solo devuelve sí o no, y cuando
falla una respuesta hay que volver a leerla para enterarse de por qué. Esta
práctica escribe la regla y, además, los motivos.

Los casos son de garantía, que es la norma que la lección no usa: tres años desde
la entrega, el número de pedido y una foto del defecto, reparación en un máximo
de 30 días y recogida a cargo de la tienda.

Te faltan tres piezas:

1. `normalizar(texto)`: quita las tildes, pone el texto en minúsculas y deja un
   solo espacio entre palabras, para que Reparación y reparación valgan lo
   mismo y para que "3 años" se encuentre dentro de la respuesta.
2. `cumple(caso, respuesta, usadas)`: la respuesta pasa el caso si se usaron
   todas las herramientas esperadas, si de cada grupo de `debe_incluir` aparece
   al menos una de sus formas, y si no sale ninguna de `no_debe_incluir`.
3. `motivos(caso, respuesta, usadas)`: la lista de fallos, en texto, para saber
   qué revisar sin volver a leer la respuesta a mano. Vacía si el caso se pasa.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 06-sesiones-y-trazas/practicas/practica_3.py

No llama a la API: las respuestas están escritas a mano. La solución está en
`soluciones/practica_3_resuelta.py`.
"""

import re
import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class Caso:
    """Una pregunta y lo que tiene que ocurrir al contestarla."""

    id: str
    debe_incluir: tuple[tuple[str, ...], ...]
    no_debe_incluir: tuple[str, ...] = ()
    herramientas: tuple[str, ...] = ()


CONSULTA = ("consultar_politica",)
CASOS = [
    Caso(
        "G01",
        (("3 años", "tres años"),),
        ("1 año", "6 meses", "dos años"),
        CONSULTA,
    ),
    Caso(
        "G02",
        (("número de pedido", "numero de pedido"), ("foto",), ("defecto",)),
        (),
        CONSULTA,
    ),
    Caso(
        "G03",
        (("reparar", "reparación", "cambiar", "cambio"), ("30 días",)),
        ("desgaste",),
        CONSULTA,
    ),
    Caso(
        "G04",
        (("recogida",), ("no", "carga", "asume", "paga"), ("envío", "envio")),
        ("4,95", "9,99"),
        CONSULTA,
    ),
]


def normalizar(texto: str) -> str:
    """Sin tildes, en minúsculas y con un solo espacio entre palabras."""
    raise NotImplementedError("Falta escribir normalizar().")


def cumple(caso: Caso, respuesta: str, usadas: list[str]) -> bool:
    """Si la respuesta pasa el caso."""
    raise NotImplementedError("Falta escribir cumple().")


def motivos(caso: Caso, respuesta: str, usadas: list[str]) -> list[str]:
    """Qué falla en la respuesta, en texto. Vacío si el caso se pasa."""
    raise NotImplementedError("Falta escribir motivos().")


if __name__ == "__main__":
    # 1. Normalizar: mayúsculas, tildes y espacios de más.
    assert normalizar("Reparación  en   30 días.") == "reparacion en 30 dias"
    assert normalizar("") == ""
    assert "3 anos" in normalizar("La garantía es de 3 años desde la entrega.")

    # 2. La regla, con respuestas escritas a mano.
    caso = CASOS[0]
    buena = "La garantía es de 3 AÑOS desde la entrega del producto."
    assert cumple(caso, buena, ["consultar_politica"]) is True

    prohibida = "Tienes 1 año de garantía desde la entrega."
    assert cumple(caso, prohibida, ["consultar_politica"]) is False
    assert cumple(caso, buena, []) is False, "sin la herramienta no vale"

    # Todas las formas de un grupo valen, y hace falta cada grupo.
    ambos = CASOS[1]
    assert cumple(ambos, "Necesito el número de pedido y una foto del defecto.", CONSULTA)
    assert not cumple(ambos, "Mándame una foto del defecto.", CONSULTA)

    # 3. Los motivos, que dicen qué revisar.
    assert motivos(caso, buena, CONSULTA) == []
    fallos = motivos(caso, prohibida, [])
    assert len(fallos) == 3, fallos
    assert any("herramienta" in f for f in fallos), fallos
    assert any("3 años" in f for f in fallos), fallos
    assert any("1 año" in f for f in fallos), fallos

    # Una respuesta correcta y bien escrita no da motivos ni los inventa.
    assert motivos(ambos, "El número de pedido y una foto del defecto.", CONSULTA) == []

    print("Práctica 3 superada: la regla dice si pasa y por qué no")