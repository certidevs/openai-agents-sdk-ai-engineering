"""Pruebas del evaluador de casos del módulo 6.

No hacen llamadas a la API ni a la red: la función que ejecuta los casos es una
de mentira escrita en cada prueba.
"""

from pathlib import Path

import pytest

from informe_casos import (
    Caso,
    Ejecucion,
    quien_gana,
    cumple,
    coste,
    evaluar,
    informe,
    leer,
    normalizar,
    escribir,
    palabras_de_media,
    superadas,
)


def casos_de_muestra() -> list[Caso]:
    return [
        Caso("01", "¿Qué estado tiene?", (("devuelto",),), ("en camino",), ("consultar",)),
        Caso("04", "¿Cuánto tarda el urgente?", (("8,95",), ("siguiente día",)), ("4,95",)),
    ]


def mentir(caso: Caso, version: str) -> dict:
    """Una respuesta de mentira: la versión B se queda corta en el caso 04."""
    respuestas = {
        ("01", "A"): "El pedido está devuelto.",
        ("01", "B"): "Devuelto.",
        ("04", "A"): "Cuesta 8,95 € y llega el siguiente día laborable.",
        ("04", "B"): "Cuesta 8,95 €.",
    }
    return {
        "respuesta": respuestas[(caso.id, version)],
        "herramientas": ("consultar",),
        "entrada": 500,
        "salida": 20,
    }


def test_normalizar_quita_tildes_y_espacios():
    assert normalizar("Está  Devuelto, ¡ya!") == "esta devuelto ya"
    assert normalizar("") == ""


def test_la_regla_pide_datos_y_herramientas():
    caso = casos_de_muestra()[0]
    assert cumple(caso, "El pedido está devuelto.", ["consultar"]) is True
    assert cumple(caso, "El pedido está devuelto.", []) is False
    assert cumple(caso, "El pedido está en camino.", ["consultar"]) is False


def test_evaluar_ejecuta_todo_y_aplica_la_regla():
    ejecuciones = evaluar(casos_de_muestra(), mentir, ("A", "B"), veces=2)
    assert len(ejecuciones) == 8
    assert all(isinstance(e, Ejecucion) for e in ejecuciones)
    assert [e.caso for e in ejecuciones[:2]] == ["01", "01"]
    assert superadas(ejecuciones, "01", "A") == 2
    assert superadas(ejecuciones, "04", "B") == 0


def test_sin_repeticiones_no_se_evalua():
    with pytest.raises(ValueError):
        evaluar(casos_de_muestra(), mentir, ("A",), veces=0)


def test_quien_gana_dice_gana_pierde_o_empata():
    assert quien_gana(3, 2) == "pierde"
    assert quien_gana(2, 3) == "gana"
    assert quien_gana(3, 3) == "igual"


def test_la_longitud_media_y_el_coste_salen_de_los_tokens():
    ejecuciones = evaluar(casos_de_muestra(), mentir, ("B",), veces=2)
    assert palabras_de_media(ejecuciones) == 2.0
    # Cuatro ejecuciones de 500 de entrada y 20 de salida: 0,00006 cada una.
    assert coste(ejecuciones, (0.10, 0.50)) == pytest.approx(0.00024)
    assert palabras_de_media([]) == 0.0


def test_el_informe_sale_con_la_tabla_y_los_rechazos():
    ejecuciones = evaluar(casos_de_muestra(), mentir, ("A", "B"), veces=2)
    texto = informe(ejecuciones, tarifas=(0.10, 0.50), veces=2)
    assert "01  2/2  2/2  igual" in texto
    assert "04  2/2  0/2  pierde" in texto
    assert "Versión A: 4 de 4" in texto
    assert "Respuestas rechazadas: 2" in texto
    assert "Cuesta 8,95 €." in texto


def test_escribir_y_leer_recuperan_la_pasada(tmp_path: Path):
    ejecuciones = evaluar(casos_de_muestra(), mentir, ("A",), veces=1)
    ruta = escribir(tmp_path / "informe.json", ejecuciones)
    leidas = leer(ruta)
    assert [(e.caso, e.version, e.correcta) for e in leidas] == [
        (e.caso, e.version, e.correcta) for e in ejecuciones
    ]
    assert leidas[0].entrada == 500