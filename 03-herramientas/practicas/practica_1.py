"""Práctica 1: una herramienta con su descripción y su dueño.

El agente necesita saber qué queda de un producto en una talla. Los datos ya
están cargados en `EXISTENCIAS` y el cliente que pregunta llega por el
contexto. Te faltan dos piezas.

1. `consultar_existencias`: una herramienta con `@function_tool`, contexto y
   dos parámetros, `producto` y `talla`. Si el producto no está en el catálogo
   devuelve `No hay registro de <producto>.`; si no hay filas de esa talla,
   `No hay unidades de <producto> en la talla <talla>.`; si las hay,
   `<producto>, talla <talla>: N unidades.` con el número entero.
2. `crear_agente(modelo)`: un `Agent` con nombre "Devoluciones", unas
   instrucciones y esa herramienta.

El docstring es la descripción que ve el modelo: escríbela para él, no para ti.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 03-herramientas/practicas/practica_1.py

Las comprobaciones miran el nombre, la descripción, el esquema y la salida real
de la herramienta, con un modelo simulado. La solución está en
`soluciones/practica_1_resuelta.py`.
"""

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

EXISTENCIAS = {
    ("Botas de nieve Aísa", "39"): 8,
    ("Zapatillas Ordesa", "42"): 0,
}
PREGUNTA = "¿Quedan botas de nieve Aísa en la 39?"


def consultar_estado_del_producto(producto: str, talla: str) -> str:
    """Busca en el catálogo cargado. Ya está hecho."""
    clave = (producto, talla)
    if producto not in {nombre for nombre, _ in EXISTENCIAS}:
        return f"No hay registro de {producto}."
    if clave not in EXISTENCIAS:
        return f"No hay unidades de {producto} en la talla {talla}."
    return f"{producto}, talla {talla}: {EXISTENCIAS[clave]} unidades."


def crear_herramienta():
    """La herramienta con su contexto y su docstring."""
    raise NotImplementedError("Falta escribir crear_herramienta().")


def crear_agente(modelo: object) -> Agent:
    """El agente con esa herramienta."""
    raise NotImplementedError("Falta escribir crear_agente().")


def ejecutar(modelo: ScriptedModel, pregunta: str, argumentos: dict) -> list[str]:
    """Ejecuta con un modelo que llama a la herramienta y devuelve sus salidas.

    Este bucle ya está hecho: solo cambia la herramienta del guion si le pones
    otro nombre.
    """
    guion = [
        [function_call("consultar_existencias", argumentos, call_id="c1")],
        [assistant_message("Consultado.")],
    ]
    modelo_local = ScriptedModel(guion)
    resultado = Runner.run_sync(
        crear_agente(modelo_local),
        pregunta,
        run_config=RunConfig(tracing_disabled=True),
    )
    assert resultado.final_output == "Consultado."
    return [
        elemento.output
        for elemento in resultado.new_items
        if type(elemento).__name__ == "ToolCallOutputItem"
    ]


if __name__ == "__main__":
    herramienta = crear_herramienta()
    assert herramienta.name == "consultar_existencias", "Ese es el nombre"
    assert len(herramienta.description or "") > 20, (
        "La descripción explica para qué sirve"
    )
    assert set(herramienta.params_json_schema["properties"]) == {
        "producto",
        "talla",
    }, "Dos parámetros, producto y talla"

    assert ejecutar(
        ScriptedModel([]), PREGUNTA, {"producto": "Botas de nieve Aísa", "talla": "39"}
    ) == ["Botas de nieve Aísa, talla 39: 8 unidades."]
    assert ejecutar(
        ScriptedModel([]),
        PREGUNTA,
        {"producto": "Zapatillas Ordesa", "talla": "51"},
    ) == ["No hay unidades de Zapatillas Ordesa en la talla 51."]
    assert ejecutar(
        ScriptedModel([]), PREGUNTA, {"producto": "Piolet", "talla": "M"}
    ) == ["No hay registro de Piolet."]

    print("Práctica 1 superada: la herramienta tiene dueño, nombre y descripción")
