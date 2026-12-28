"""Pruebas del almacén de conversaciones del módulo 6.

No hacen llamadas a la API ni a la red: los elementos de la conversación se
escriben a mano con `add_items` y la sesión vive en memoria o en un fichero
temporal.
"""

import asyncio
from pathlib import Path

import pytest

from memoria import Memoria, contar, es_turno, identificador, recortar_por_turnos


def turno(cliente: str = "hola", agente: str = "hola") -> list[dict]:
    """Un turno entero: la pregunta del cliente y la respuesta."""
    return [{"role": "user", "content": cliente}, {"role": "assistant", "content": agente}]


def charla(turnos: int = 3) -> list[dict]:
    elementos: list[dict] = []
    for numero in range(1, turnos + 1):
        elementos += turno(f"pregunta {numero}", f"respuesta {numero}")
    return elementos


def correr(corutina):
    return asyncio.run(corutina)


def test_el_identificador_depende_del_cliente_y_del_chat():
    propio = identificador("7f3a", "web-101")
    assert propio == identificador("7f3a", "web-101")
    assert propio != identificador("b1c2", "web-101")
    assert propio != identificador("7f3a", "web-102")


def test_sin_cliente_o_sin_chat_no_hay_conversacion():
    with pytest.raises(ValueError):
        identificador("", "web-101")
    with pytest.raises(ValueError):
        identificador("7f3a", "")


def test_recortar_deja_turnos_enteros_y_no_parte_ninguno():
    elementos = charla(4)
    cortada = recortar_por_turnos(elementos, turnos=2)
    assert cortada == elementos[4:]
    assert all(es_turno(e) == (i == 0 or i == 2) for i, e in enumerate(cortada))
    assert [e["content"] for e in cortada][0] == "pregunta 3"


def test_si_caben_todos_turnos_sale_la_conversacion_entera():
    elementos = charla(2)
    assert recortar_por_turnos(elementos, turnos=6) == elementos


def test_un_limite_cero_es_un_error():
    with pytest.raises(ValueError):
        recortar_por_turnos(charla(2), turnos=0)


def test_sin_mensajes_del_cliente_no_se_recorta_nada():
    assert recortar_por_turnos([{"role": "assistant", "content": "hola"}]) == []


def test_contar_cuenta_por_tipo():
    elementos = charla(2) + [{"type": "function_call", "name": "consultar_pedido"}]
    assert contar(elementos) == {"user": 2, "assistant": 2, "function_call": 1}


def test_deshacer_turno_quita_el_turno_entero(tmp_path: Path):
    memoria = Memoria(tmp_path / "conversaciones.db")
    sesion = memoria.abrir(cliente="7f3a", chat="web-101")

    async def probar():
        await sesion.add_items(charla(2))
        await sesion.add_items(
            [
                {"role": "user", "content": "perdón"},
                {"role": "function_call", "name": "anular"},
                {"role": "function_call_output", "output": "hecho"},
                {"role": "assistant", "content": "anulado"},
            ]
        )
        assert await memoria.tipos(sesion) == {
            "user": 3,
            "assistant": 3,
            "function_call": 1,
            "function_call_output": 1,
        }
        borrados = await memoria.deshacer_turno(sesion)
        assert borrados == 4
        assert [e["content"] for e in await memoria.elementos(sesion)] == [
            "pregunta 1",
            "respuesta 1",
            "pregunta 2",
            "respuesta 2",
        ]

    correr(probar())


def test_deshacer_en_una_conversacion_vacia_no_toca_nada(tmp_path: Path):
    memoria = Memoria(tmp_path / "conversaciones.db")
    sesion = memoria.abrir(cliente="7f3a", chat="web-101")
    assert correr(memoria.deshacer_turno(sesion)) == 0


def test_borrar_deja_intacta_la_conversacion_de_otro_cliente(tmp_path: Path):
    memoria = Memoria(tmp_path / "conversaciones.db")
    ana = memoria.abrir(cliente="ana", chat="web-101")
    luis = memoria.abrir(cliente="luis", chat="web-101")

    async def probar():
        await ana.add_items(turno("mi pedido es el 56128", "anotado"))
        await luis.add_items(turno("qué pedido te di", "no lo sé"))
        await memoria.borrar(ana)
        assert await memoria.tipos(ana) == {}
        assert await memoria.tipos(luis) == {"user": 1, "assistant": 1}

    correr(probar())


def test_dos_clientes_distintos_no_comparten_historial(tmp_path: Path):
    memoria = Memoria(tmp_path / "conversaciones.db")
    ana = memoria.abrir(cliente="ana", chat="chat-web")
    luis = memoria.abrir(cliente="luis", chat="chat-web")

    async def probar():
        await ana.add_items(turno("el pedido 56128", "anotado"))
        assert await memoria.elementos(luis) == []

    correr(probar())


def test_la_entrada_limitada_manda_el_turno_nuevo_entero(tmp_path: Path):
    memoria = Memoria(tmp_path / "conversaciones.db")
    configuracion = memoria.entrada_limitada(None, turnos=1)
    assert configuracion.session_input_callback is not None
    historial = charla(3)
    nuevos = [{"role": "user", "content": "¿y a Canarias?"}]
    entrada = configuracion.session_input_callback(historial, nuevos)
    assert entrada == historial[4:] + nuevos