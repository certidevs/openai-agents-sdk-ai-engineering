import asyncio

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

modelo = ScriptedModel([[assistant_message("No debería llegar a ejecutarse.")]])
agente_prueba = Agent(
    name="Devoluciones",
    instructions="Responde sobre devoluciones.",
    model=modelo,
)


async def dentro_del_bucle():
    try:
        Runner.run_sync(
            agente_prueba,
            "¿Cuál es el plazo?",
            run_config=RunConfig(tracing_disabled=True),
        )
    except RuntimeError as error:
        print(type(error).__name__ + ":", error)


asyncio.run(dentro_del_bucle())
print("Llamadas al modelo:", len(modelo.calls))
