"""Esqueleto de una aplicación con un agente y una herramienta.

Punto de partida para un proyecto propio: la configuración viene de
`configuracion.py`, el agente tiene una sola herramienta de lectura y el
resultado se imprime con sus tokens. Copia esta carpeta, cambia `RUTA_DATOS`,
las instrucciones y la herramienta, y sigue añadiendo piezas.

    uv run python 01-fundamentos/plantillas/aplicacion.py "¿Dónde está el pedido 56233?"

Pruebas de esta pieza en `tests/test_esqueleto.py`.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

from agents import Agent, RunResult, Runner
from agents.decorators import tool

from configuracion import Configuracion, cargar_configuracion

# En tu proyecto, la carpeta de datos que tengas al lado del script.
RUTA_DATOS = Path("datos")

INSTRUCCIONES = (
    "Eres el agente de atención de Brújula. Consulta consultar_pedido antes de "
    "decir el estado de un pedido. Responde en español, en una frase, en texto "
    "plano y sin Markdown. No confirmes pagos ni cambios: solo puedes leer."
)


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Lee el estado de un pedido sin modificarlo."""
    ruta = RUTA_DATOS / "pedidos.csv"
    with ruta.open(encoding="utf-8", newline="") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {pedido['estado']}."
    return f"No existe el pedido {pedido_id}."


def crear_agente(config: Configuracion, modelo: object | None = None) -> Agent:
    """Monta el agente. `modelo` permite probarlo con un modelo simulado."""
    return Agent(
        name="Atención",
        instructions=INSTRUCCIONES,
        model=modelo if modelo is not None else config.modelo,
        tools=[consultar_pedido],
    )


def responder(agente: Agent, pregunta: str, config: Configuracion) -> RunResult:
    """Ejecuta una pregunta y devuelve el resultado entero."""
    return Runner.run_sync(agente, pregunta, run_config=config.ejecucion)


def main(argv: list[str]) -> int:
    pregunta = " ".join(argv[1:]) or "¿Dónde está el pedido 56233?"
    config = cargar_configuracion()
    agente = crear_agente(config)
    resultado = responder(agente, pregunta, config)
    print("Pregunta:", pregunta)
    for elemento in resultado.new_items:
        if type(elemento).__name__ == "ToolCallOutputItem":
            print("Herramienta:", elemento.output)
    print("Agente:", resultado.last_agent.name)
    print("Respuesta:", " ".join(str(resultado.final_output).split()))
    for numero, respuesta in enumerate(resultado.raw_responses, start=1):
        uso = respuesta.usage
        print(f"Turno {numero}: {uso.input_tokens} entrada, {uso.output_tokens} salida")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))