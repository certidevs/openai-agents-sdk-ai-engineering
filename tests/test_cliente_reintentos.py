"""Pruebas del cliente con reintentos del módulo 5.

No hacen llamadas a la API ni a la red: la operación que falla la escribe cada
prueba y los ficheros van a carpetas temporales.
"""

import json
from pathlib import Path

import pytest

from cliente_reintentos import Reintentos


def test_un_intento_sobra_y_no_se_reintenta():
    cliente = Reintentos(intentos=3)
    assert cliente.llamar(lambda: "ok", nombre="consulta") == "ok"
    assert len(cliente.historial) == 1
    assert cliente.historial[0].error is None
    assert cliente.pendientes == []


def test_falla_dos_veces_y_al_tercero_va():
    veces = {"cuenta": 0}

    def inestable() -> str:
        veces["cuenta"] += 1
        if veces["cuenta"] < 3:
            raise ConnectionError("sin conexión")
        return "Respondido"

    cliente = Reintentos(intentos=3, espera=0.0)
    assert cliente.llamar(inestable, nombre="transporte") == "Respondido"
    assert len(cliente.historial) == 3
    assert cliente.historial[0].error is not None
    assert cliente.historial[2].error is None
    assert cliente.pendientes == []


def test_si_se_agota_se_lanza_el_error_y_queda_pendiente():
    def siempre_falla() -> str:
        raise ConnectionError("el sistema no responde")

    cliente = Reintentos(intentos=2, espera=0.0)
    with pytest.raises(ConnectionError):
        cliente.llamar(siempre_falla, nombre="transporte")
    assert len(cliente.historial) == 2
    assert len(cliente.pendientes) == 1
    assert cliente.pendientes[0].intentos == 2
    assert "no responde" in cliente.pendientes[0].ultimo_error


def test_un_error_que_no_merece_reintento_no_se_reintenta():
    veces = {"cuenta": 0}

    def mala_peticion() -> str:
        veces["cuenta"] += 1
        raise ValueError("argumento mal escrito")

    cliente = Reintentos(intentos=4, espera=0.0)
    with pytest.raises(ValueError):
        cliente.llamar(mala_peticion, nombre="consulta")
    assert veces["cuenta"] == 1
    assert len(cliente.historial) == 1


def test_se_puede_cambiar_que_se_reintenta():
    def siempre_falla() -> str:
        raise TimeoutError("tarde")

    cliente = Reintentos(intentos=2, espera=0.0, reintentar=(TimeoutError,))
    with pytest.raises(TimeoutError):
        cliente.llamar(siempre_falla)
    assert len(cliente.historial) == 2


def test_sin_intentos_no_se_puede_construir():
    with pytest.raises(ValueError):
        Reintentos(intentos=0)


def test_la_reserva_sale_cuando_todo_falla():
    def siempre_falla() -> str:
        raise ConnectionError("caído")

    reserva = "Ahora mismo no puedo completar tu consulta. Lo revisamos."
    cliente = Reintentos(intentos=2, espera=0.0)
    assert cliente.con_reserva(siempre_falla, reserva, nombre="atencion") == reserva
    assert len(cliente.pendientes) == 1
    assert "Pendientes de revisión: 1" in cliente.resumen()


def test_la_reserva_no_tapa_un_resultado_bueno():
    cliente = Reintentos(intentos=2, espera=0.0)
    assert cliente.con_reserva(lambda: "Pedido 56233: En camino.", "reserva") == (
        "Pedido 56233: En camino."
    )


def test_el_resumen_cuenta_por_operacion():
    cliente = Reintentos(intentos=2, espera=0.0)
    cliente.llamar(lambda: "a", nombre="ficha")
    cliente.llamar(lambda: "b", nombre="ficha")
    cliente.llamar(lambda: "c", nombre="politica")
    assert cliente.por_operacion() == {"ficha": 2, "politica": 1}
    resumen = cliente.resumen()
    assert "Intentos: 3" in resumen
    assert "ficha: 2" in resumen
    assert "Pendientes de revisión: 0" in resumen


def test_guardar_deja_los_intentos_y_los_pendientes(tmp_path: Path):
    def siempre_falla() -> str:
        raise ConnectionError("caído")

    cliente = Reintentos(intentos=1, espera=0.0)
    with pytest.raises(ConnectionError):
        cliente.llamar(siempre_falla, nombre="transporte")
    ruta = cliente.guardar(tmp_path / "intentos.jsonl")
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 2
    assert json.loads(lineas[0])["operacion"] == "transporte"
    assert json.loads(lineas[1])["pendiente"]["intentos"] == 1