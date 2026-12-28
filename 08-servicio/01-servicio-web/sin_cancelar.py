import asyncio

from agents import RunConfig, Runner
from openai.types.responses import ResponseTextDeltaEvent

from tienda import CUENTAS, agente

PREGUNTA = "Explícame con detalle todas las normas de envío."
CONFIG = RunConfig(tracing_disabled=True)


async def probar(cancelar: bool):
    resultado = Runner.run_streamed(
        agente, PREGUNTA, context=CUENTAS["token-de-ana"], run_config=CONFIG
    )
    eventos = resultado.stream_events()
    async for evento in eventos:
        if evento.type == "raw_response_event" and isinstance(
            evento.data, ResponseTextDeltaEvent
        ):
            break
    if cancelar:
        resultado.cancel()
    await eventos.aclose()
    async for _ in resultado.stream_events():
        pass
    uso = resultado.context_wrapper.usage
    print(
        f"cancelar={cancelar}: respuesta entera = {resultado.final_output is not None}, "
        f"tokens de salida = {uso.output_tokens}"
    )


async def main():
    await probar(cancelar=False)
    await probar(cancelar=True)


asyncio.run(main())
