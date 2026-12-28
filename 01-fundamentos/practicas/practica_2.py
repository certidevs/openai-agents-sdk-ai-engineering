"""Práctica 2: leer lo que pasó en una ejecución.

Una ejecución deja rastro: los elementos por los que pasó, lo que devolvió cada
herramienta y cuántas veces se llamó al modelo. Escribe las cuatro funciones
que faltan para poder contar ese rastro:

1. `responder(agente, pregunta, max_turns)`: ejecuta con `Runner.run_sync`,
   trazas desactivadas y ese límite de turnos, y devuelve el resultado entero.
2. `recorrido(resultado)`: la lista con el tipo de cada elemento de `new_items`,
   en orden.
3. `salidas_herramienta(resultado)`: lo que devolvieron las herramientas, en
   orden, sin los elementos que no son una salida.
4. `turnos(resultado)`: cuántas llamadas al modelo hubo.

Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde
la carpeta del repositorio:

    uv run python 01-fundamentos/practicas/practica_2.py

Las comprobaciones usan un modelo simulado, así que no gastan saldo. La solución
está en `soluciones/practica_2_resuelta.py`.
"""

from agents import Agent, RunConfig, Runner
from agents.decorators import tool
from agents.exceptions import MaxTurnsExceeded
from agents.testing import ScriptedModel, assistant_message, function_call

PREGUNTA = "¿Dónde está el pedido 56233?"
ESTADO = "Pedido 56233: En camino."


def modelo_simulado() -> ScriptedModel:
    """Un modelo que llama a la herramienta y después responde. Ya está hecho."""
    return ScriptedModel(
        [
            [
                function_call(
                    "consultar_pedido", {"pedido_id": "56233"}, call_id="consulta_1"
                )
            ],
            [assistant_message(ESTADO)],
        ]
    )


def crear_agente(modelo: object) -> Agent:
    """El agente de prueba, con la herramienta de lectura. Ya está hecho."""

    @tool
    def consultar_pedido(pedido_id: str) -> str:
        """Lee el estado de un pedido sin modificarlo."""
        return f"Pedido {pedido_id}: En camino."

    return Agent(
        name="Devoluciones",
        instructions="Consulta el pedido antes de responder.",
        model=modelo,
        tools=[consultar_pedido],
    )


def responder(agente: Agent, pregunta: str, max_turns: int):
    """Ejecuta una pregunta con ese límite de turnos y devuelve el resultado."""
    raise NotImplementedError("Falta escribir responder().")


def recorrido(resultado) -> list[str]:
    """El tipo de cada elemento de new_items, en orden."""
    raise NotImplementedError("Falta escribir recorrido().")


def salidas_herramienta(resultado) -> list[str]:
    """Lo que devolvieron las herramientas, en orden."""
    raise NotImplementedError("Falta escribir salidas_herramienta().")


def turnos(resultado) -> int:
    """Cuántas llamadas al modelo hubo en la ejecución."""
    raise NotImplementedError("Falta escribir turnos().")


if __name__ == "__main__":
    resultado = responder(crear_agente(modelo_simulado()), PREGUNTA, max_turns=3)
    assert resultado.final_output == ESTADO
    assert recorrido(resultado) == [
        "ToolCallItem",
        "ToolCallOutputItem",
        "MessageOutputItem",
    ], "Ese es el recorrido de una ejecución con una herramienta"
    assert salidas_herramienta(resultado) == [ESTADO]
    assert turnos(resultado) == 2, "Una llamada para decidir y otra para responder"

    # Con un turno de menos, la ejecución se para y salta MaxTurnsExceeded.
    try:
        responder(crear_agente(modelo_simulado()), PREGUNTA, max_turns=1)
    except MaxTurnsExceeded:
        print("Con max_turns=1 la ejecución se para, como debe ser")
    else:
        raise AssertionError("Con un turno no habría tiempo de llamar a la herramienta")

    print("Práctica 2 superada: el rastro de la ejecución se puede leer")
