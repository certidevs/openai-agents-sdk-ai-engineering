from pathlib import Path

from agents import Agent, ModelSettings, RunConfig, Runner, function_tool
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
MODELO = elegir_modelo() or "gpt-6-luna"
CONFIG = RunConfig(tracing_disabled=True)
resultados_internos = []


@function_tool
def leer_devoluciones() -> str:
    """Consulta coste y plazo del cambio de talla."""
    return Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


@function_tool
def leer_envios() -> str:
    """Consulta plazos y opciones de entrega de Brújula."""
    return Path("datos/politicas/envios.md").read_text(encoding="utf-8")


async def guardar(nombre, resultado) -> str:
    resultados_internos.append((nombre, resultado))
    return str(resultado.final_output)


def extractor(nombre):
    async def extraer(resultado):
        return await guardar(nombre, resultado)
    return extraer


def llamadas_en_respuesta(respuesta) -> int:
    return sum(
        type(elemento).__name__ == "ResponseFunctionToolCall"
        for elemento in respuesta.output
    )


devoluciones = Agent(
    name="Devoluciones",
    instructions=(
        "Consulta la política de cambios y contesta solo sobre coste y condiciones."
    ),
    model=MODELO,
    tools=[leer_devoluciones],
)
envios = Agent(
    name="Envios",
    instructions="Consulta la política de envíos y contesta solo sobre plazos y tarifas.",
    model=MODELO,
    tools=[leer_envios],
)
principal = Agent(
    name="Recepcion",
    instructions=(
        "Para contestar sobre cambio y entrega, consulta en paralelo a Devoluciones "
        "y Envios. Necesitas ambas respuestas. Resume al cliente sin prometer existencias."
    ),
    model=MODELO,
    model_settings=ModelSettings(parallel_tool_calls=True),
    tools=[
        devoluciones.as_tool(
            tool_name="consultar_devoluciones",
            tool_description="Consulta coste y condiciones del cambio.",
            custom_output_extractor=extractor("Devoluciones"),
        ),
        envios.as_tool(
            tool_name="consultar_envios",
            tool_description="Consulta plazos y opciones de entrega.",
            custom_output_extractor=extractor("Envios"),
        ),
    ],
)
resultado = Runner.run_sync(
    principal,
    "Quiero cambiar por una talla 42 las zapatillas del pedido 56128. "
    "¿Cuánto cuesta y pueden llegar mañana? Consulta a los dos especialistas.",
    max_turns=5,
    run_config=CONFIG,
)
print("Herramientas pedidas:", ", ".join(i.tool_name for i in resultado.new_items
      if type(i).__name__ == "ToolCallItem"))
print()
print(
    "Especialistas en una respuesta:",
    max(map(llamadas_en_respuesta, resultado.raw_responses)),
)
print()
print("Agente que firma:", resultado.last_agent.name)
respuestas = list(resultado.raw_responses) + [
    respuesta for _, run in resultados_internos for respuesta in run.raw_responses
]
entrada = sum(r.usage.input_tokens for r in respuestas)
salida = sum(r.usage.output_tokens for r in respuestas)
print(f"Tokens de las tres ejecuciones: {entrada} entrada, {salida} salida")
