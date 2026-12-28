"""Una ejecución vista por dentro: el árbol de tramos y lo que hay en ellos.

Ejecuta la consulta con el traspaso y las dos herramientas, y después dibuja los
tramos que ha guardado `ArchivoTrazas`, con sus tiempos. Luego abre dos tramos,
el de la herramienta que lee el pedido y el de la primera llamada al modelo, para
ver qué datos del cliente viajan en la traza.

Llama a la API tres veces (una por cada llamada al modelo, más o menos).

    uv run python 06-sesiones-y-trazas/03-trazas/arbol_de_tramos.py
"""

import asyncio

from agents import RunConfig, Runner, add_trace_processor

from agentes import PREGUNTA, crear_agentes
from procesador_archivo import ArchivoTrazas, datos_de, dibujar


async def main() -> None:
    trazador = ArchivoTrazas("trazas.jsonl")
    add_trace_processor(trazador)
    recepcion, _ = crear_agentes()

    # workflow_name da nombre a la traza y group_id junta las de una conversación.
    configuracion = RunConfig(workflow_name="Atención Brújula", group_id="chat-web-101")
    resultado = await Runner.run(recepcion, PREGUNTA, run_config=configuracion)
    uso = resultado.context_wrapper.usage
    print("Agente final:", resultado.last_agent.name)
    print("Peticiones:", uso.requests, "| tokens:", uso.total_tokens)
    print(resultado.final_output)
    print()

    print(trazador.traza["workflow_name"], "| grupo:", trazador.traza["group_id"])
    dibujar(trazador.tramos)
    print()

    herramienta = datos_de(trazador.tramos, "function", "consultar_pedido")
    llamada = datos_de(trazador.tramos, "response")
    if herramienta:
        print("La herramienta recibe: ", herramienta.get("input"))
        print("La herramienta devuelve:", herramienta.get("output"))
    if llamada:
        entrada = llamada.get("input")
        print("Entrada del modelo:    ", str(entrada)[:120])
    print()
    print("Ese mensaje del cliente está en trazas.jsonl, palabra por palabra.")


if __name__ == "__main__":
    asyncio.run(main())