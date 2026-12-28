"""Pruebas del registro de herramientas del módulo 3.

No hacen llamadas a la API ni a la red: las herramientas son funciones de
prueba y el registro se escribe en carpetas temporales.
"""

import json
from pathlib import Path

import pytest

from auditoria import Registro


def test_apunta_la_llamada_con_sus_argumentos_y_su_salida():
    registro = Registro()

    @registro.envolver
    def consultar_pedido(pedido_id: str) -> str:
        """Lee el estado de un pedido."""
        return f"Pedido {pedido_id}: Entregado."

    assert consultar_pedido("56128") == "Pedido 56128: Entregado."
    assert len(registro.llamadas) == 1
    llamada = registro.llamadas[0]
    assert llamada.herramienta == "consultar_pedido"
    assert llamada.argumentos == {"pedido_id": "56128"}
    assert llamada.salida == "Pedido 56128: Entregado."
    assert llamada.error is None


def test_conserva_el_docstring_para_function_tool():
    registro = Registro()

    @registro.envolver
    def consultar_existencias(producto: str, talla: str) -> str:
        """Devuelve las unidades que quedan."""
        return f"{producto} {talla}: 3 unidades."

    assert consultar_existencias.__doc__ == "Devuelve las unidades que quedan."
    assert consultar_existencias("Botas", "42") == "Botas 42: 3 unidades."
    assert registro.llamadas[0].argumentos == {
        "producto": "Botas",
        "talla": "42",
    }


def test_un_error_se_apunta_y_se_vuelve_a_lanzar():
    registro = Registro()

    @registro.envolver
    def anular_pedido(pedido_id: str) -> str:
        """Anula un pedido."""
        raise ConnectionError("el sistema no responde")

    with pytest.raises(ConnectionError):
        anular_pedido("56266")
    assert len(registro.fallos()) == 1
    assert "no responde" in registro.fallos()[0].error
    assert registro.por_herramienta() == {"anular_pedido": 1}


def test_el_resumen_cuenta_y_avisa():
    registro = Registro()

    def consulta(pedido_id: str) -> str:
        return pedido_id

    envuelta = registro.envolver(consulta, "consultar_pedido")
    envuelta("56128")
    envuelta("56266")
    assert "Llamadas: 2" in registro.resumen()
    assert "consultar_pedido: 2" in registro.resumen()
    assert "sin errores" in registro.resumen()


def test_guardar_escribe_una_linea_por_llamada(tmp_path: Path):
    ruta = tmp_path / "registro.jsonl"
    registro = Registro(ruta)

    @registro.envolver
    def consultar_pedido(pedido_id: str) -> str:
        """Lee el estado de un pedido."""
        return f"Pedido {pedido_id}: En camino."

    consultar_pedido("56233")
    guardado = registro.guardar()
    lineas = guardado.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 1
    dato = json.loads(lineas[0])
    assert dato["herramienta"] == "consultar_pedido"
    assert dato["argumentos"] == {"pedido_id": "56233"}


def test_sin_ruta_no_escribe_nada(tmp_path: Path):
    ruta = tmp_path / "no_deberia_existir.jsonl"
    registro = Registro()
    registro.envolver(lambda pedido_id: pedido_id, "consultar_pedido")("56128")
    assert ruta.exists() is False
    with pytest.raises(ValueError):
        registro.guardar()