"""Solución de la práctica 2: un aviso cuando la herramienta falla.

Ejecuta las mismas comprobaciones que `practica_2.py`, con las funciones hechas.

    uv run python 03-herramientas/practicas/soluciones/practica_2_resuelta.py
"""

import sys
from pathlib import Path

from agents import Agent, function_tool
from agents.testing import ScriptedModel, assistant_message, function_call

# La práctica y la solución comparten la herramienta, el guion y el bucle.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import practica_2  # noqa: E402
from practica_2 import (  # noqa: E402
    consultar_transportista,
    salida_de_la_herramienta,
)


def aviso(contexto: object, error: Exception) -> str:
    return (
        "La herramienta de transporte no está disponible ahora mismo. "
        "Dile al cliente que lo intentas más tarde."
    )


def crear_agente(modelo: object, con_aviso: bool = True) -> Agent:
    herramienta = (
        function_tool(consultar_transportista, failure_error_function=aviso)
        if con_aviso
        else function_tool(consultar_transportista)
    )
    return Agent(
        name="Devoluciones",
        instructions=(
            "Eres la atención al cliente de la tienda Brújula. Responde en "
            "español, en una frase y en texto plano."
        ),
        model=modelo,
        tools=[herramienta],
    )


# El bucle de la práctica llama a su propia crear_agente: aquí se cambia la suya.
practica_2.crear_agente = crear_agente


if __name__ == "__main__":
    guion = lambda: ScriptedModel(
        [
            [
                function_call(
                    "consultar_transportista",
                    practica_2.ARGUMENTOS,
                    call_id="c1",
                )
            ],
            [assistant_message(practica_2.RESPUESTA)],
        ]
    )

    propio = aviso(None, ConnectionError("prueba")).strip()
    con_aviso = salida_de_la_herramienta(guion(), con_aviso=True).strip()
    assert con_aviso == propio, "El modelo recibe exactamente tu aviso"
    assert "10.0.0.7" not in con_aviso, (
        "El aviso no puede llevar la dirección interna del sistema"
    )
    assert "ConnectionError" not in con_aviso, "Ni el tipo del error"

    sin_aviso = salida_de_la_herramienta(guion(), con_aviso=False).strip()
    assert sin_aviso != propio, (
        "Sin aviso propio no llega tu texto: llega una línea genérica"
    )
    assert "error" in sin_aviso.lower(), "Y no dice qué se puede hacer"

    print("Práctica 2 resuelta: el modelo recibe un aviso, no una línea genérica")