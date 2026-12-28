"""La misma ejecución con trace_include_sensitive_data=False.

La pregunta sigue llegando al modelo: el ajuste solo cambia lo que se anota en la
traza. Se van los argumentos y los resultados de las herramientas y la entrada de
las llamadas al modelo, y se mantienen los nombres de agentes y herramientas, el
orden, los tiempos y los tokens.

Llama a la API dos veces.

    uv run python 06-sesiones-y-trazas/03-trazas/traza_sin_datos.py
"""

import asyncio

from agents import RunConfig, Runner, add_trace_processor

from agentes import PREGUNTA, crear_agentes
from procesador_archivo import ArchivoTrazas, datos_de, dibujar


async def main() -> None:
    trazador = ArchivoTrazas("trazas-sin-datos.jsonl")
    add_trace_processor(trazador)
    recepcion, _ = crear_agentes()

    sin_datos = RunConfig(
        workflow_name="Atención Brújula",
        group_id="chat-web-101",
        trace_include_sensitive_data=False,
    )
    await Runner.run(recepcion, PREGUNTA, run_config=sin_datos)

    herramienta = datos_de(trazador.tramos, "function", "consultar_pedido")
    llamada = datos_de(trazador.tramos, "response")
    print("La herramienta recibe: ", herramienta.get("input") if herramienta else None)
    print("La herramienta devuelve:", herramienta.get("output") if herramienta else None)
    print("Entrada del modelo:    ", llamada.get("input") if llamada else None)
    print()
    dibujar(trazador.tramos)
    print()
    print("Para todo el servidor sin tocar código: OPENAI_AGENTS_TRACE_INCLUDE_SENSITIVE_DATA=0")


if __name__ == "__main__":
    asyncio.run(main())