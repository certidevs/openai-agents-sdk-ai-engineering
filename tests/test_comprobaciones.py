"""Pruebas del programa que ejecuta la lista de comprobación del módulo 7.

No llaman a la API ni a la red: los puntos son funciones escritas en cada prueba.
"""

import asyncio

import pytest

from comprobaciones import Lista, Resultado, ejemplo


def test_un_punto_bien_no_devuelve_nada():
    lista = Lista()
    lista.anadir("todo en orden", lambda: "")
    assert lista.ejecutar() == 0
    assert lista.informe() == f"{'todo en orden':<43}bien\nPuntos sin resolver: 0"


def test_un_punto_dice_qué_falta():
    lista = Lista()
    lista.anadir("una sesión por cliente", lambda: "Sofía ve lo que escribió Alba")
    assert lista.ejecutar() == 1
    assert "FALTA: Sofía ve lo que escribió Alba" in lista.informe()


def test_acepta_funciones_async():
    async def punto():
        await asyncio.sleep(0)
        return "falta la clave de caché"

    lista = Lista()
    lista.anadir("la caché", punto)
    assert lista.ejecutar() == 1
    assert lista.resultados[0] == Resultado("la caché", "falta la clave de caché")


def test_un_punto_roto_cuenta_como_falta_y_no_para_los_demás():
    def roto():
        raise RuntimeError("el modelo no responde")

    lista = Lista()
    lista.anadir("roto", roto)
    lista.anadir("bueno", lambda: "")
    assert lista.ejecutar() == 1
    assert "la comprobación falla con RuntimeError" in lista.informe()
    assert lista.informe().count("bien") == 1


def test_no_se_repiten_nombres_ni_cosas_que_no_se_pueden_ejecutar():
    lista = Lista()
    lista.anadir("dos veces", lambda: "")
    with pytest.raises(ValueError):
        lista.anadir("dos veces", lambda: "")
    with pytest.raises(TypeError):
        lista.anadir("no es función", "una cadena")


def test_el_informe_acepta_un_ancho_a_medida():
    lista = Lista()
    lista.anadir("corto", lambda: "falta algo")
    lista.ejecutar()
    assert lista.informe(ancho=10).startswith(f"{'corto':<10}FALTA: falta algo")


def test_ejemplo_de_muestra():
    muestra = ejemplo()
    assert muestra.ejecutar() == 1
    assert "Puntos sin resolver: 1" in muestra.informe()
