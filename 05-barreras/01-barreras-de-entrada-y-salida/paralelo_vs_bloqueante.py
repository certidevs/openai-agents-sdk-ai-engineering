import asyncio

from agents import (
    Agent,
    AgentHooks,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    RunConfig,
    Runner,
    input_guardrail,
)
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()


class Revision(BaseModel):
    es_de_tienda: bool


revisor = Agent(
    name="Revisor",
    instructions="True si trata de pedidos o tienda. False para deberes.",
    model="gpt-6-luna",
    output_type=Revision,
)


async def medir(modo: str, paralelo: bool) -> None:
    gasto = {"iniciadas": 0, "entrada": 0, "salida": 0}
    agente_terminado = asyncio.Event()

    class Contador(AgentHooks):
        async def on_llm_start(self, ctx, agent, system_prompt, input_items):
            gasto["iniciadas"] += 1

        async def on_llm_end(self, ctx, agent, response):
            gasto["entrada"] += response.usage.input_tokens
            gasto["salida"] += response.usage.output_tokens
            agente_terminado.set()

    @input_guardrail(run_in_parallel=paralelo)
    async def filtro(ctx, agente, entrada) -> GuardrailFunctionOutput:
        res = await Runner.run(revisor, entrada, context=ctx.context, max_turns=2)
        if paralelo:
            await agente_terminado.wait()
        return GuardrailFunctionOutput(
            output_info=res.final_output,
            tripwire_triggered=not res.final_output.es_de_tienda,
        )

    agente = Agent(
        name="Atencion",
        instructions="Responde dudas de la tienda en dos frases.",
        model="gpt-6.1-terra",
        input_guardrails=[filtro],
        hooks=Contador(),
    )
    mensaje = "Resuelve esta ecuación: 3x + 5 = 20 y explica los pasos."
    try:
        await Runner.run(
            agente, mensaje, max_turns=2, run_config=RunConfig(tracing_disabled=True)
        )
    except InputGuardrailTripwireTriggered as error:
        raw = len(error.run_data.raw_responses) if error.run_data else 0
        print(f"{modo}: {gasto} | raw_responses={raw}")


async def main() -> None:
    await medir("bloqueante", False)
    print()
    await medir("paralelo  ", True)


asyncio.run(main())
