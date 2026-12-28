import asyncio
import json

from agents import RunConfig, RunHooks, Runner
from dotenv import load_dotenv

from conversacion import (
    PREGUNTA,
    agente,
    buscar_pedidos,
    conversacion_larga,
    pedidos_de,
)

load_dotenv()
PRESUPUESTO = 5_000  # tokens por pregunta


class PresupuestoSuperado(Exception):
    pass


class Presupuesto(RunHooks):
    async def on_llm_start(self, context, agent, system_prompt, input_items):
        previstos = len(json.dumps(input_items, default=str)) // 4  # estimación gruesa
        gastados = context.usage.total_tokens
        if gastados + previstos > PRESUPUESTO:
            llamada = context.usage.requests + 1
            raise PresupuestoSuperado(
                f"la llamada {llamada} sumaría unos {previstos} tokens a {gastados}"
            )


async def atender(quien, sesion=None):
    try:
        resultado = await Runner.run(
            quien,
            PREGUNTA,
            session=sesion,
            hooks=Presupuesto(),
            max_turns=4,
            run_config=RunConfig(tracing_disabled=True),
        )
        return resultado.final_output
    except PresupuestoSuperado as motivo:
        print(f"  cortado: {motivo}")
        return "Lo reviso con una persona y te contesto."


async def main():
    for herramienta in (buscar_pedidos, pedidos_de):
        print(f"== con {herramienta.name}")
        sesion = await conversacion_larga()
        print(f"  {await atender(agente(herramienta), sesion)}")


if __name__ == "__main__":
    asyncio.run(main())
