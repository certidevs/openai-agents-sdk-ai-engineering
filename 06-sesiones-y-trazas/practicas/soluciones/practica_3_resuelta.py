"""Solución de la práctica 3 del módulo 6: la regla de un caso con sus motivos.

    uv run python 06-sesiones-y-trazas/practicas/soluciones/practica_3_resuelta.py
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
    plano = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", plano.casefold()).split())


def cumple(caso: Caso, respuesta: str, usadas: list[str]) -> bool:
    """Si la respuesta pasa el caso."""
    return not motivos(caso, respuesta, usadas)


def motivos(caso: Caso, respuesta: str, usadas: list[str]) -> list[str]:
    """Qué falla en la respuesta, en texto. Vacío si el caso se pasa."""
    texto = normalizar(respuesta)
    fallos: list[str] = []

    for nombre in caso.herramientas:
        if nombre not in usadas:
            fallos.append(f"Falta la herramienta {nombre}.")

    for formas in caso.debe_incluir:
        if not any(normalizar(forma) in texto for forma in formas):
            alternativas = " o ".join(formas)
            fallos.append(f"Falta el dato: {alternativas}.")

    for prohibido in caso.no_debe_incluir:
        if normalizar(prohibido) in texto:
            fallos.append(f"Dice algo prohibido: {prohibido}.")

    return fallos


if __name__ == "__main__":
    assert normalizar("Reparación  en   30 días.") == "reparacion en 30 dias"
    assert normalizar("") == ""
    assert "3 anos" in normalizar("La garantía es de 3 años desde la entrega.")

    caso = CASOS[0]
    buena = "La garantía es de 3 AÑOS desde la entrega del producto."
    assert cumple(caso, buena, ["consultar_politica"]) is True

    prohibida = "Tienes 1 año de garantía desde la entrega."
    assert cumple(caso, prohibida, ["consultar_politica"]) is False
    assert cumple(caso, buena, []) is False

    ambos = CASOS[1]
    assert cumple(ambos, "Necesito el número de pedido y una foto del defecto.", CONSULTA)
    assert not cumple(ambos, "Mándame una foto del defecto.", CONSULTA)

    assert motivos(caso, buena, CONSULTA) == []
    fallos = motivos(caso, prohibida, [])
    assert len(fallos) == 3, fallos
    assert any("herramienta" in f for f in fallos)
    assert any("3 años" in f for f in fallos)
    assert any("1 año" in f for f in fallos)

    assert motivos(ambos, "El número de pedido y una foto del defecto.", CONSULTA) == []

    print("Práctica 3 resuelta")