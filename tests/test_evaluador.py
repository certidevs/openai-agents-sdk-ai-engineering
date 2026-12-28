"""Pruebas del evaluador del módulo 2.

No hacen llamadas a la API: la función que ejecuta el agente es una de mentira
y los casos se escriben en un CSV temporal.
"""

import json
from pathlib import Path

from evaluador import Caso, Informe, Prediccion
from evaluador import evaluar, guardar, informar, leer_casos


def casos_de_muestra() -> list[Caso]:
    return [
        Caso(1, "Mi pedido lleva una semana parado", "envio", "alta"),
        Caso(2, "Quiero cambiar la talla", "devolucion", "normal"),
        Caso(3, "La cremallera se rompió", "garantia", "normal"),
        Caso(4, "Me han cobrado dos veces", "cobro", "alta"),
    ]


def test_leer_casos_convierte_el_identificador(tmp_path: Path):
    ruta = tmp_path / "casos.csv"
    ruta.write_text(
        "mensaje_id,texto,categoria,urgencia\n"
        '7,"Quiero devolverlo","devolucion","normal"\n',
        encoding="utf-8",
    )
    casos = leer_casos(ruta)
    assert len(casos) == 1
    assert casos[0].mensaje_id == 7
    assert casos[0].texto == "Quiero devolverlo"


def test_un_agente_perfecto_no_tiene_fallidos():
    informe = evaluar(casos_de_muestra(), lambda caso: Prediccion(caso.categoria, caso.urgencia))
    assert informe.total == 4
    assert informe.acierto_categoria == 100.0
    assert informe.acierto_urgencia == 100.0
    assert informe.fallidos == []
    assert informe.sin_respuesta == []


def test_un_fallo_de_categoria_y_de_urgencia_se_cuenta_dos_veces():
    def agente_mentira(caso: Caso) -> Prediccion:
        if caso.mensaje_id == 1:
            return Prediccion("producto", "normal")
        return Prediccion(caso.categoria, caso.urgencia)

    informe = evaluar(casos_de_muestra(), agente_mentira)
    assert informe.acierto_categoria == 75.0
    assert informe.acierto_urgencia == 75.0
    assert [fallo["mensaje_id"] for fallo in informe.fallidos] == [1]
    assert informe.fallidos[0]["esperado"] == "envio"
    assert informe.fallidos[0]["obtenido"] == "producto"


def test_una_categoria_no_prevista_se_anota():
    def categoria_rara(caso: Caso) -> Prediccion:
        return Prediccion("otro", caso.urgencia)

    informe = evaluar(casos_de_muestra()[:1], categoria_rara)
    assert informe.categorias_raras == [1]
    assert informe.acierto_categoria == 0.0


def test_una_excepcion_no_para_el_informe():
    def agente_roto(caso: Caso) -> Prediccion:
        if caso.mensaje_id == 2:
            raise TimeoutError("el modelo no contestó")
        return Prediccion(caso.categoria, caso.urgencia)

    informe = evaluar(casos_de_muestra(), agente_roto)
    assert informe.total == 4
    assert informe.sin_respuesta == [2]
    assert informe.acierto_categoria == 75.0


def test_informar_y_guardar_dejan_el_detalle(tmp_path: Path):
    informe = evaluar(casos_de_muestra(), lambda caso: Prediccion("producto", "normal"))
    texto = informar(informe)
    assert "Categoría correcta: 0.0%" in texto
    assert "mensaje 1:" in texto

    ruta = guardar(informe, tmp_path / "informe.json")
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    assert datos["total"] == 4
    assert len(datos["fallidos"]) == 4


def test_un_informe_vacio_no_divide_entre_cero():
    informe = Informe(total=0, categoria_ok=0, urgencia_ok=0)
    assert informe.acierto_categoria == 0.0
    assert "Mensajes evaluados: 0" in informar(informe)