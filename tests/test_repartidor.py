"""Pruebas del repartidor del módulo 4.

No hacen llamadas a la API ni a la red: el reparto es código y la ejecución se
sustituye por una función de prueba.
"""

import pytest

from repartidor import Repartidor, Reparto, normalizar


def repartidor_de_prueba() -> Repartidor:
    return Repartidor(
        {
            "Pedidos": ("pedido", "envio", "seguimiento", "factura"),
            "Devoluciones": ("devolucion", "cambio", "reembolso", "garantia"),
        }
    )


def test_normalizar_quita_tildes_y_mayusculas():
    assert normalizar("DeVolución") == "devolucion"
    assert normalizar("ENVÍO") == "envio"


def test_sin_reglas_no_se_puede_repartir():
    with pytest.raises(ValueError):
        Repartidor({})


def test_la_palabra_concreta_gana():
    repartidor = repartidor_de_prueba()
    assert repartidor.area_de("¿Hay seguimiento de mi pedido?") == "Pedidos"
    assert repartidor.area_de("Quiero un cambio de talla") == "Devoluciones"
    assert repartidor.area_de("¿Dónde está mi pedido?") == "Pedidos"


def test_en_un_empate_gana_la_regla_que_se_declaro_primero():
    repartidor = Repartidor(
        {"Devoluciones": ("pedido",), "Pedidos": ("pedido",)}
    )
    assert repartidor.area_de("Mi pedido no llega") == "Devoluciones"


def test_sin_palabra_concreta_va_al_area_por_defecto():
    assert repartidor_de_prueba().area_de("¿Qué talla me recomiendo?") == "Tienda"


def test_el_area_por_defecto_se_puede_cambiar():
    repartidor = Repartidor({"Pedidos": ("pedido",)}, por_defecto="Otra")
    assert repartidor.area_de("hola") == "Otra"


def test_repartir_apunta_cada_mensaje():
    repartidor = repartidor_de_prueba()
    bandeja = [(1, "Mi pedido no llega"), (2, "Quiero un cambio"), (3, "hola")]
    repartidor.repartir(bandeja)
    assert [reparto.area for reparto in repartidor.repartos] == [
        "Pedidos",
        "Devoluciones",
        "Tienda",
    ]
    assert repartidor.por_area() == {"Pedidos": 1, "Devoluciones": 1, "Tienda": 1}
    assert "Mensajes repartidos: 3" in repartidor.resumen()
    assert "Sin regla concreta: 1" in repartidor.resumen()


def test_ejecutar_se_llama_con_el_reparto():
    repartidor = repartidor_de_prueba()
    vistos: list[Reparto] = []

    def agente_mentira(reparto: Reparto) -> str:
        vistos.append(reparto)
        return f"{reparto.area} responde"

    resultados = repartidor.repartir(
        [(7, "Quiero el reembolso")], ejecutar=agente_mentira
    )
    assert resultados == [(7, "Devoluciones responde")]
    assert len(vistos) == 1
    assert vistos[0].mensaje_id == 7


def test_sin_ejecutar_solo_reparte():
    repartidor = repartidor_de_prueba()
    assert repartidor.repartir([(1, "hola")]) == []
    assert len(repartidor.repartos) == 1