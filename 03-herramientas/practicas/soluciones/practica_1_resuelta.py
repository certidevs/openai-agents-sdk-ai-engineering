"""Solución de la práctica 1: una herramienta con su descripción y su dueño.

Ejecuta las mismas comprobaciones que `practica_1.py`, con las funciones hechas.

    uv run python 03-herramientas/practicas/soluciones/practica_1_resuelta.py
"""

import sys
from pathlib import Path

from agents import Agent
from agents.testing import ScriptedModel

# La práctica y la solución comparten los datos, las preguntas y el bucle.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import practica_1  # noqa: E402
from practica_1 import (  # noqa: E402
    EXISTENCIAS,
    PREGUNTA,
    consultar_estado_del_producto,
    ejecutar,
)


def crear_herramienta():
    from agents import function_tool

    @function_tool
    def consultar_existencias(producto: str, talla: str) -> str:
        """Devuelve las unidades que quedan de un producto en una talla.

        Args:
            producto: Nombre del producto tal como figura en la tienda.
            talla: Talla, por ejemplo 42 o M.
        """
        return consultar_estado_del_producto(producto, talla)

    return consultar_existencias


def crear_agente(modelo: object) -> Agent:
    return Agent(
        name="Devoluciones",
        instructions=(
            "Eres la atención al cliente de la tienda Brújula. Responde en "
            "español, en una frase y en texto plano."
        ),
        model=modelo,
        tools=[crear_herramienta()],
    )


# El bucle de la práctica llama a su propia crear_agente: aquí se cambia la suya.
practica_1.crear_agente = crear_agente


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

    print("Práctica 1 resuelta: la herramienta tiene dueño, nombre y descripción")