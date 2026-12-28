import asyncio

from agents import Agent, RunConfig, Runner
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
agente = Agent(
    name="Devoluciones",
    instructions="Saluda brevemente en español.",
    model=elegir_modelo() or "gpt-6-luna",
)


async def main():
    resultado = await Runner.run(
        agente,
        "Saluda.",
        run_config=RunConfig(tracing_disabled=True),
    )
    print("Runner.run completó la ejecución.")
    print(resultado.final_output)


if __name__ == "__main__":
    asyncio.run(main())
