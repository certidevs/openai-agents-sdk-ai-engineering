import asyncio
from pathlib import Path
from uuid import uuid4

from agents import Agent, ModelSettings, RunConfig, Runner
from agents.run_config import CallModelData, ModelInputData
from dotenv import load_dotenv
from openai.types.shared import Reasoning

load_dotenv()
POLITICAS = sorted(Path("datos/politicas").glob("*.md"))
NORMAS = "\n\n".join(f.read_text(encoding="utf-8") for f in POLITICAS)
NORMAS += "\n\nCatálogo:\n" + Path("datos/productos.csv").read_text(encoding="utf-8")
PRUEBAS = [  # modelo, dónde van las normas, quién pone la clave
    ("gpt-6-luna", "instructions", "el SDK"),
    ("gpt-6-luna", "instructions", "tú"),
    ("gpt-6.2-sol", "instructions", "tú"),
    ("gpt-6.2-sol", "mensaje", "tú"),
]


def como_mensaje(datos: CallModelData) -> ModelInputData:
    """Las instrucciones pasan a ser el primer mensaje de la entrada."""
    actual = datos.model_data
    reglas = {"role": "developer", "content": actual.instructions}
    return ModelInputData(input=[reglas, *actual.input], instructions=None)


async def probar(modelo, donde, clave):
    propia = {"prompt_cache_key": f"brujula-{uuid4().hex[:8]}"}
    agente = Agent(
        name="Normas",
        instructions=f"Prueba {uuid4().hex[:8]}\n{NORMAS}",  # empieza sin caché
        model=modelo,
        model_settings=ModelSettings(
            reasoning=Reasoning(effort="low"),
            extra_args=propia if clave == "tú" else None,
        ),
    )
    filtro = como_mensaje if donde == "mensaje" else None
    config = RunConfig(tracing_disabled=True, call_model_input_filter=filtro)
    for pregunta in ["¿Cuánto cuesta el envío urgente?", "¿Qué plazo tengo?"]:
        resultado = await Runner.run(agente, pregunta, run_config=config)
    detalle = resultado.context_wrapper.usage.input_tokens_details
    leidos, escritos = detalle.cached_tokens, detalle.cache_write_tokens
    print(f"{modelo:12}{donde:14}{clave:8}{leidos:>7}{escritos:>9}")


async def main():
    print(f"{'modelo':12}{'normas en':14}{'clave':8}{'leídos':>7}{'escritos':>9}")
    for prueba in PRUEBAS:
        await probar(*prueba)


asyncio.run(main())
