import asyncio
from pathlib import Path

from agents import Agent, RunConfig, Runner
from dotenv import load_dotenv
from openai.types.responses import ResponseTextDeltaEvent

load_dotenv()
politica = Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")
agente_largo = Agent(
    name="Devoluciones",
    instructions=(
        "Explica fielmente la política de devoluciones de la tienda. Escribe una "
        "respuesta detallada de seis párrafos, con plazos, estado, coste y reembolso.\n\n"
        + politica
    ),
    model="gpt-6-luna",
)


async def principal() -> None:
    resultado = Runner.run_streamed(
        agente_largo,
        "Explica la política completa de devoluciones.",
        run_config=RunConfig(tracing_disabled=True),
    )
    fragmentos = []
    cancelada = False
    async for evento in resultado.stream_events():
        if (
            evento.type == "raw_response_event"
            and isinstance(evento.data, ResponseTextDeltaEvent)
        ):
            fragmentos.append(evento.data.delta)
            if len("".join(fragmentos)) >= 120 and not cancelada:
                resultado.cancel()
                cancelada = True
    texto_parcial = "".join(fragmentos)
    print("Cancelación solicitada:", cancelada)
    print("Texto conservado en el cliente:", repr(texto_parcial[:120]))
    print("final_output:", resultado.final_output)
    print("Elementos completos del resultado:", len(resultado.new_items))


asyncio.run(principal())
