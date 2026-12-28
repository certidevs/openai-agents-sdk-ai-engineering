"""Solución de la práctica 2 del módulo 8: el texto, listo para sonar.

    uv run python 08-voz-y-produccion/practicas/soluciones/practica_2_resuelta.py
"""

import re

MARKDOWN = "**Pedido 56266**: sigue **en preparación**.\n- Llega el lunes.\n- Te aviso cuando salga."
LARGO = (
    "El pedido 56266 sigue en preparación en el almacén de Zaragoza. "
    "Sale del almacén el mismo día si pides entrega estándar y el lunes si pides urgente. "
    "Si prefieres la recogida en tienda, también puedes cambiar la talla sin coste."
)

SIGNOS = re.compile(r"[*#`>\"]")
LISTA = re.compile(r"^\s*[-*]\s+", re.MULTILINE)


def limpiar(texto: str) -> str:
    """El texto sin los signos que no se pueden oír."""
    sin_lista = LISTA.sub("", texto)
    sin_signos = SIGNOS.sub("", sin_lista)
    return " ".join(sin_signos.split())


def trozos(texto: str, maximo: int = 160) -> list[str]:
    """El texto partido en trozos que no pasen de maximo caracteres."""
    resultado: list[str] = []
    pendiente = texto.strip()
    while pendiente:
        corte = pendiente.find(".")
        if corte == -1 or corte > maximo:
            if len(pendiente) <= maximo:
                resultado.append(pendiente)
                break
            corte = pendiente.rfind(" ", 0, maximo + 1)  # el último espacio que quepa
            if corte == -1:
                corte = maximo
        trozo = pendiente[: corte + 1].strip()
        pendiente = pendiente[corte + 1 :].strip()
        if trozo:
            resultado.append(trozo)
    return resultado


def duracion(texto: str, palabras_por_minuto: int = 170) -> float:
    """Los segundos estimados de la respuesta, con un decimal."""
    palabras = len(texto.split())
    return round(palabras / palabras_por_minuto * 60, 1)


if __name__ == "__main__":
    assert limpiar(MARKDOWN) == (
        "Pedido 56266: sigue en preparación. Llega el lunes. Te aviso cuando salga."
    )
    assert limpiar("  `datos` \"y\" más # texto  ") == "datos y más texto"

    cortos = trozos(limpiar(MARKDOWN), maximo=40)
    assert cortos == [
        "Pedido 56266: sigue en preparación.",
        "Llega el lunes.",
        "Te aviso cuando salga.",
    ], cortos

    largos = trozos(LARGO, maximo=80)
    assert all(len(t) <= 80 for t in largos), largos
    assert " ".join(largos).split() == LARGO.split(), "no se puede perder ninguna palabra"
    assert trozos("") == []

    assert duracion("una " * 17) == 6.0
    assert duracion("") == 0.0

    print("Práctica 2 superada: lo que suena sale de tu código, no del chat")
