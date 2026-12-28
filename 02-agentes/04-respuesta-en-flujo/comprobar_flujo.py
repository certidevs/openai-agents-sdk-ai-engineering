import asyncio
from collections import Counter

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message
from openai.types.responses import ResponseTextDeltaEvent


async def principal() -> None:
    texto_esperado = "El cambio de talla es gratuito."
    modelo = ScriptedModel([[assistant_message(texto_esperado)]])
    agente = Agent(
        name="Devoluciones",
        instructions="Responde en una frase.",
        model=modelo,
    )
    resultado = Runner.run_streamed(
        agente,
        "¿Cuánto cuesta el cambio?",
        run_config=RunConfig(tracing_disabled=True),
    )
    print("Antes de consumir:", resultado.final_output)
    familias = Counter()
    fragmentos = []
    async for evento in resultado.stream_events():
        familias[evento.type] += 1
        if (
            evento.type == "raw_response_event"
            and isinstance(evento.data, ResponseTextDeltaEvent)
        ):
            fragmentos.append(evento.data.delta)
    texto = "".join(fragmentos)
    assert texto == texto_esperado
    assert resultado.final_output == texto_esperado
    assert modelo.last_call is not None
    print("Familias:", dict(familias))
    print("Texto recibido:", texto)
    print("Respuesta final:", resultado.final_output)


asyncio.run(principal())
