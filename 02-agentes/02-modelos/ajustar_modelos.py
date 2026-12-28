from pathlib import Path
from statistics import median
from time import perf_counter

from agents import (
    Agent,
    ModelRetrySettings,
    ModelSettings,
    RunConfig,
    Runner,
    retry_policies,
)
from dotenv import load_dotenv
from openai.types.shared import Reasoning

load_dotenv()
politica = Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")
config = RunConfig(tracing_disabled=True)

clasificador = Agent(
    name="Clasificador",
    instructions=(
        "Clasifica el mensaje en envio, devolucion, garantia, producto o cobro. "
        "Devuelve solo la categoría, sin explicación."
    ),
    model="gpt-6-luna",
    model_settings=ModelSettings(
        reasoning=Reasoning(effort="none"),
        timeout=30,
        retry=ModelRetrySettings(
            max_retries=2,
            policy=retry_policies.network_error(),
        ),
    ),
)

agente_devoluciones = Agent(
    name="Devoluciones",
    instructions=(
        "Aplica esta política sin inventar datos. Si falta la fecha de entrega, "
        "no deduzcas que el plazo sigue abierto. Responde en una frase de "
        "máximo 20 palabras.\n\n" + politica
    ),
    model="gpt-6-luna",
    model_settings=ModelSettings(
        reasoning=Reasoning(effort="high"),
        timeout=30,
        retry=ModelRetrySettings(
            max_retries=2,
            policy=retry_policies.network_error(),
        ),
    ),
)


def medir(tarea: str, agente: Agent, mensaje: str) -> None:
    muestras = []
    respuesta = None
    for _ in range(3):
        inicio = perf_counter()
        respuesta = Runner.run_sync(agente, mensaje, run_config=config)
        muestras.append(
            (respuesta.raw_responses[0].usage.total_tokens, perf_counter() - inicio)
        )
    respuesta_visible = respuesta.final_output.replace("; ", ". ")
    print(tarea, respuesta_visible)
    print("Tokens:", f"{median(x[0] for x in muestras):.0f}", "(mediana de 3)")
    print("Tiempo:", f"{median(x[1] for x in muestras):.2f} s", "(mediana de 3)")


medir(
    "Clasificación (none):",
    clasificador,
    "¿Las botas Teide admiten crampones semiautomáticos?",
)
medir(
    "Política (high):",
    agente_devoluciones,
    "El pedido 56128 figura entregado. ¿Puedo cambiar las zapatillas por un 42 "
    "y cuánto cuesta? No conozco la fecha de entrega.",
)
