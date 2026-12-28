import asyncio

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

modelo = ScriptedModel(
    [
        [assistant_message("Respuesta síncrona")],
        [assistant_message("Respuesta asíncrona")],
        [assistant_message("Respuesta en flujo")],
    ]
)
agente_prueba = Agent(
    name="Devoluciones",
    instructions="Responde brevemente.",
    model=modelo,
)
config_prueba = RunConfig(tracing_disabled=True)
sincrono = Runner.run_sync(agente_prueba, "Primera prueba", run_config=config_prueba)
print("run_sync:", sincrono.final_output)
print()


async def main():
    asincrono = await Runner.run(
        agente_prueba, "Segunda prueba", run_config=config_prueba
    )
    print("run:", asincrono.final_output)
    print()
    flujo = Runner.run_streamed(
        agente_prueba, "Tercera prueba", run_config=config_prueba
    )
    async for _evento in flujo.stream_events():
        pass
    print("run_streamed:", flujo.final_output)


asyncio.run(main())
