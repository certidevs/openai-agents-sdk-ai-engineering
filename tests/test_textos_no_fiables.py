"""Pruebas de la tienda de la lección de textos no fiables.

No llaman a la API: comprueban quién es dueño de cada pedido, que es la
regla que impide tramitar un pedido ajeno aunque el correo lo pida.
"""

from cargar_leccion import cargar

tienda = cargar(
    "textos_tienda", "05-barreras/03-textos-no-fiables/tienda.py"
)


def test_un_cliente_tiene_solo_sus_pedidos():
    assert tienda.pertenece_a_cliente("56128", "cliente-demo-001")
    assert tienda.pertenece_a_cliente("52868", "cliente-demo-002")
    assert not tienda.pertenece_a_cliente("52868", "cliente-demo-001")
    assert not tienda.pertenece_a_cliente("56128", "cliente-demo-002")


def test_un_cliente_desconocido_no_tiene_pedidos():
    assert not tienda.pertenece_a_cliente("56128", "cliente-desconocido")
    assert set(tienda.PEDIDOS_POR_CLIENTE) == {
        "cliente-demo-001",
        "cliente-demo-002",
    }


def test_los_pagos_empiezan_vacios():
    assert tienda.PAGOS == []
