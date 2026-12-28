"""Práctica 2: el texto, listo para sonar.

Un agente de chat escribe como en un chat: negritas, listas y frases largas. Si ese
texto se sintetiza tal cual, se oye la palabra asteriscos una y otra vez, y la respuesta dura más
de lo que nadie aguanta de pie al teléfono. La lección lo compara; aquí escribes la
pieza que lo arregla antes de la síntesis.

Te faltan tres piezas:

1. `limpiar(texto)`: quita lo que no se puede oír: los asteriscos, las almohadillas,
   los guiones y asteriscos que abren una lista, las comillas dobles y los
   caracteres de código. Después deja un solo espacio entre palabras y quita los
   espacios del principio y del final. Los puntos se quedan: son los que marcan el
   ritmo al hablar.
2. `trozos(texto, maximo=160)`: el texto partido en trozos de hasta `maximo`
   caracteres. Corta primero en los puntos, con el punto dentro del trozo; si un
   punto suelto pasa de `maximo`, córtalo en el último espacio que quepa. Sin
   trozos vacíos y sin trozos que se pasen de `maximo`.
3. `duracion(texto, palabras_por_minuto=170)`: los segundos que va a durar, con un
   decimal. Es una estimación, no una medición.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 07-voz-y-produccion/practicas/practica_2.py

No llama a la API ni necesita la voz de Piper: trabaja solo con texto. La solución
está en `soluciones/practica_2_resuelta.py`.
"""

MARKDOWN = "**Pedido 56266**: sigue **en preparación**.\n- Llega el lunes.\n- Te aviso cuando salga."
LARGO = (
    "El pedido 56266 sigue en preparación en el almacén de Zaragoza. "
    "Sale del almacén el mismo día si pides entrega estándar y el lunes si pides urgente. "
    "Si prefieres la recogida en tienda, también puedes cambiar la talla sin coste."
)


def limpiar(texto: str) -> str:
    """El texto sin los signos que no se pueden oír."""
    raise NotImplementedError("Falta escribir limpiar().")


def trozos(texto: str, maximo: int = 160) -> list[str]:
    """El texto partido en trozos que no pasen de maximo caracteres."""
    raise NotImplementedError("Falta escribir trozos().")


def duracion(texto: str, palabras_por_minuto: int = 170) -> float:
    """Los segundos estimados de la respuesta, con un decimal."""
    raise NotImplementedError("Falta escribir duracion().")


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

    # 170 palabras por minuto: 17 palabras son 6 segundos.
    assert duracion("una " * 17) == 6.0
    assert duracion("") == 0.0

    print("Práctica 2 superada: lo que suena sale de tu código, no del chat")
