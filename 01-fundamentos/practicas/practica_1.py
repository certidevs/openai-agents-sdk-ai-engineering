"""Práctica 1: montar el agente y comprobarlo sin gastar.

La tienda quiere un agente de devoluciones que responda con la política en la
mano y que solo pueda leer el estado de un pedido. El montaje ya está casi
hecho: la política, las reglas y la herramienta de lectura están escritas. Te
faltan tres piezas.

1. `instrucciones()`: une `REGLAS` y la política en un solo texto.
2. `crear_agente(modelo)`: monta el `Agent` con nombre "Devoluciones", esas
   instrucciones, la herramienta `consultar_pedido` y el modelo que recibe.
3. `responder(agente, pregunta)`: ejecuta la pregunta con
   `Runner.run_sync` y un `RunConfig` con las trazas desactivadas, y devuelve
   `final_output`.

Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde
la carpeta del repositorio:

    uv run python 01-fundamentos/practicas/practica_1.py

Cuando pasen las comprobaciones de abajo, la práctica está hecha. La solución
está en `soluciones/practica_1_resuelta.py`, y también se puede ejecutar.
"""

import csv
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.decorators import tool
from agents.testing import ScriptedModel, assistant_message

RUTA_DATOS = Path("datos")
REGLAS = """Responde en español, en una frase y en texto plano.
Usa solo la política y lo que devuelva la herramienta. No prometas acciones."""
PREGUNTA = "¿Puedo devolver las zapatillas del pedido 56128?"
RESPUESTA = "Sí. Puedes devolverlas dentro de los 30 días naturales."


def leer_politica() -> str:
    """Devuelve el texto de la política de devoluciones. Ya está hecho."""
    return (RUTA_DATOS / "politicas" / "devoluciones.md").read_text(
        encoding="utf-8"
    )


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Lee el estado de un pedido sin modificarlo. Ya está hecho."""
    ruta = RUTA_DATOS / "pedidos.csv"
    with ruta.open(encoding="utf-8", newline="") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {pedido['estado']}."
    return f"No existe el pedido {pedido_id}."


def instrucciones() -> str:
    """Las reglas de respuesta y la política, en un solo texto.

    El orden no importa, pero la política tiene que estar entera: el modelo no
    puede adivinar los plazos.
    """
    raise NotImplementedError("Falta escribir instrucciones().")


def crear_agente(modelo: object) -> Agent:
    """El agente de devoluciones, con el modelo que le pases.

    Una sola herramienta, la de lectura: este agente no puede cambiar pedidos
    ni aprobar reembolsos.
    """
    raise NotImplementedError("Falta escribir crear_agente().")


def responder(agente: Agent, pregunta: str) -> str:
    """Ejecuta una pregunta y devuelve la respuesta final."""
    raise NotImplementedError("Falta escribir responder().")


if __name__ == "__main__":
    agente = crear_agente("gpt-6-luna")
    assert agente.name == "Devoluciones", "El agente se llama Devoluciones"
    assert [h.name for h in agente.tools] == [
        "consultar_pedido"
    ], "Solo tiene la herramienta de lectura"
    assert "30 días naturales" in agente.instructions, (
        "Las instrucciones llevan la política entera"
    )
    assert agente.model == "gpt-6-luna", "Usa el modelo que le pasan"

    modelo = ScriptedModel([[assistant_message(RESPUESTA)]])
    assert responder(crear_agente(modelo), PREGUNTA) == RESPUESTA
    assert [h.name for h in modelo.last_call.tools] == ["consultar_pedido"], (
        "El modelo ve la misma herramienta"
    )
    print("Práctica 1 superada: el agente está montado y se comprueba sin gastar")
