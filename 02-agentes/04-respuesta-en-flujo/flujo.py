import asyncio
import csv
from collections import Counter
from pathlib import Path
from statistics import median
from time import perf_counter

from agents import Agent, ModelSettings, RunConfig, Runner
from agents.decorators import tool
from dotenv import load_dotenv
from openai.types.responses import ResponseTextDeltaEvent

from ajustes import elegir_modelo

load_dotenv()
CONFIG = RunConfig(tracing_disabled=True)
PREGUNTA = (
    "El pedido 56128 consta como entregado. Recibí las zapatillas hace diez días, "
    "sin usar y con etiquetas. ¿Puedo cambiarlas por un 42?"
)


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Lee el estado de un pedido sin modificarlo."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {fila['estado']}."
    return f"No existe el pedido {pedido_id}."


@tool
def leer_politica_devoluciones() -> str:
    """Lee la política vigente de cambios y devoluciones."""
    return Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


agente = Agent(
    name="Devoluciones",
    instructions=(
        "Responde en español y en dos frases como máximo. Para preguntas de cambio "
        "o devolución, consulta primero consultar_pedido y después "
        "leer_politica_devoluciones. Usa solo esos datos y el mensaje. No inventes "
        "una fecha de entrega. Si una herramienta no resuelve una parte, dilo."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[consultar_pedido, leer_politica_devoluciones],
    model_settings=ModelSettings(parallel_tool_calls=False, timeout=30),
)


async def medir_sin_flujo() -> float:
    inicio = perf_counter()
    await Runner.run(agente, PREGUNTA, max_turns=4, run_config=CONFIG)
    return perf_counter() - inicio


async def medir_con_flujo(mostrar: bool) -> tuple[float, object]:
    inicio = perf_counter()
    resultado = Runner.run_streamed(
        agente, PREGUNTA, max_turns=4, run_config=CONFIG
    )
    if resultado.final_output is None:
        try:
            resultado.final_output.strip()
        except AttributeError:
            if mostrar:
                print("Lectura temprana: AttributeError, final_output aún es None")

    contadores = Counter()
    primer_texto = None
    fragmentos = []
    if mostrar:
        print("\nProgreso en vivo:")
    async for evento in resultado.stream_events():
        contadores[evento.type] += 1
        if evento.type == "agent_updated_stream_event":
            if mostrar:
                print("Agente activo:", evento.new_agent.name)
        elif evento.type == "run_item_stream_event":
            if evento.name == "tool_called":
                nombre = evento.item.tool_name
                if mostrar and nombre == "consultar_pedido":
                    print("Progreso: buscando el pedido")
                elif mostrar and nombre == "leer_politica_devoluciones":
                    print("Progreso: leyendo la norma")
            elif evento.name == "tool_output" and mostrar:
                salida_herramienta = str(evento.item.output)
                if len(salida_herramienta) <= 120:
                    print("Resultado de herramienta:", salida_herramienta)
                else:
                    print("Progreso: norma cargada")
        elif (
            evento.type == "raw_response_event"
            and isinstance(evento.data, ResponseTextDeltaEvent)
        ):
            if primer_texto is None and evento.data.delta.strip():
                primer_texto = perf_counter() - inicio
                if mostrar:
                    print("Respuesta:", end=" ", flush=True)
            fragmentos.append(evento.data.delta)
            if mostrar:
                print(evento.data.delta, end="", flush=True)

    if primer_texto is None:
        raise RuntimeError("La ejecución acabó sin un fragmento de texto")
    if mostrar:
        print()
        familias = {
            "agente": contadores["agent_updated_stream_event"],
            "elementos": contadores["run_item_stream_event"],
            "respuesta": contadores["raw_response_event"],
        }
        print("Familias:", familias)
        tokens_entrada = sum(r.usage.input_tokens for r in resultado.raw_responses)
        tokens_salida = sum(r.usage.output_tokens for r in resultado.raw_responses)
        print(f"Tokens: {tokens_entrada} entrada + {tokens_salida} salida")
        print("Agente final:", resultado.last_agent.name)
        print("Respuesta completa:", resultado.final_output)
    return primer_texto, resultado


async def comparar_con_flujo() -> list[float]:
    tiempos = []
    for pasada in range(3):
        primero, _resultado = await medir_con_flujo(mostrar=pasada == 0)
        tiempos.append(primero)
    return tiempos


async def main() -> None:
    sin_flujo = [await medir_sin_flujo() for _ in range(3)]
    con_flujo = await comparar_con_flujo()
    print(
        "\nPrimer texto sin flujo (mediana de 3, al terminar):",
        f"{median(sin_flujo):.2f} s",
    )
    print(
        "Primer texto con flujo (mediana de 3):",
        f"{median(con_flujo):.2f} s",
    )
    print("Medidas sin flujo:", [round(x, 2) for x in sin_flujo])
    print("Medidas con flujo:", [round(x, 2) for x in con_flujo])


asyncio.run(main())
