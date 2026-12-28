"""Pruebas del interruptor de apagado del módulo 7.

No llaman a la API ni a la red: quien atiende es una función de mentira.
"""

import asyncio
import json
from pathlib import Path

import pytest

from interruptor import Interruptor, atender, registrar


def interruptor_de(tmp_path: Path) -> Interruptor:
    return Interruptor(tmp_path / "apagado")


def test_apagar_es_crear_un_fichero_y_encender_borrarlo(tmp_path: Path):
    interruptor = interruptor_de(tmp_path)
    assert interruptor.apagado is False
    interruptor.apagar()
    assert interruptor.apagado is True
    assert (tmp_path / "apagado").exists()
    interruptor.encender()
    assert interruptor.apagado is False
    interruptor.encender()  # encender dos veces no revienta


def test_con_el_interruptor_puesto_no_se_llama_a_nadie(tmp_path: Path):
    interruptor = interruptor_de(tmp_path)
    interruptor.apagar()
    llamadas = []

    def atiende(mensaje: str) -> str:
        llamadas.append(mensaje)
        return "Tu pedido sale hoy."

    destino, texto = asyncio.run(atender(interruptor, "Hoy te contesta una persona.", atiende, "hola"))
    assert (destino, texto) == ("reserva", "Hoy te contesta una persona.")
    assert llamadas == []


def test_sin_interruptor_sale_lo_que_contesta(tmp_path: Path):
    destino, texto = asyncio.run(
        atender(interruptor_de(tmp_path), "reserva", lambda _: "Tu pedido sale hoy.", "hola")
    )
    assert (destino, texto) == ("enviar", "Tu pedido sale hoy.")


def test_un_fallo_queda_dentro_y_sale_la_reserva(tmp_path: Path):
    def falla(mensaje: str) -> str:
        raise TimeoutError("el modelo no responde")

    destino, texto = asyncio.run(
        atender(interruptor_de(tmp_path), "Hoy te contesta una persona.", falla, "hola")
    )
    assert (destino, texto) == ("reserva", "Hoy te contesta una persona.")


def test_el_registro_guarda_una_linea_por_parada(tmp_path: Path):
    registro = tmp_path / "paradas.jsonl"
    interruptor = interruptor_de(tmp_path)

    def falla(mensaje: str) -> str:
        raise TimeoutError("el modelo no responde")

    asyncio.run(atender(interruptor, "reserva", falla, "hola", registro))
    interruptor.apagar()
    asyncio.run(atender(interruptor, "reserva", falla, "hola", registro))
    lineas = [json.loads(x) for x in registro.read_text(encoding="utf-8").splitlines()]
    assert [x["motivo"] for x in lineas] == ["TimeoutError", "apagado"]
    assert all("hora" in x for x in lineas)


def test_registrar_sin_registro_no_falla(tmp_path: Path):
    destino, _ = asyncio.run(
        atender(interruptor_de(tmp_path), "reserva", lambda _: "x", "hola")
    )
    assert destino == "enviar"
    assert not (tmp_path / "paradas.jsonl").exists()


def test_tambien_acepta_una_funcion_async(tmp_path: Path):
    async def atiende(mensaje: str) -> str:
        await asyncio.sleep(0)
        return "Contesto en un segundo."

    destino, texto = asyncio.run(atender(interruptor_de(tmp_path), "reserva", atiende, "hola"))
    assert (destino, texto) == ("enviar", "Contesto en un segundo.")


def test_registrar_escribe_json_sin_escapes_raros(tmp_path: Path):
    ruta = tmp_path / "r.jsonl"
    registrar(ruta, {"motivo": "el modelo no responde"})
    assert ruta.read_text(encoding="utf-8").strip() == '{"motivo": "el modelo no responde"}'
    with pytest.raises(TypeError):  # algo que no se puede serializar
        registrar(ruta, {"a": object()})
