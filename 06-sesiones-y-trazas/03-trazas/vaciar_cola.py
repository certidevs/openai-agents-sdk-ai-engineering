"""Por qué una traza recién terminada no sale en el panel: la cola.

El SDK no envía cada tramo en cuanto termina. Su `BatchTraceProcessor` los pone
en cola y los manda por lotes cada pocos segundos, y al cerrarse el programa con
normalidad hace un último intento. Aquí se añade un exportador que en lugar de
enviar cuenta lo que recibe, con el plazo alargado a un minuto, y se llama a
`flush_traces()` para vaciar la cola en el momento.

Llama a la API dos veces.

    uv run python 06-sesiones-y-trazas/03-trazas/vaciar_cola.py
"""

import asyncio

from agents import RunConfig, Runner, add_trace_processor
from agents.tracing import flush_traces
from agents.tracing.processor_interface import TracingExporter
from agents.tracing.processors import BatchTraceProcessor

from agentes import PREGUNTA, crear_agentes


class Contador(TracingExporter):
    """Cuenta lo que le llega en lugar de enviarlo."""

    enviados = 0

    def export(self, items) -> None:
        self.enviados += len(items)


async def main() -> None:
    contador = Contador()
    add_trace_processor(BatchTraceProcessor(contador, schedule_delay=60))
    recepcion, _ = crear_agentes()
    sin_datos = RunConfig(trace_include_sensitive_data=False)

    await Runner.run(recepcion, PREGUNTA, run_config=sin_datos)
    print("Enviados al terminar la ejecución:", contador.enviados)
    flush_traces()
    print("Enviados tras flush_traces():     ", contador.enviados)
    print()
    print("Son la traza y sus tramos. En un proceso que sigue atendiendo trabajos,")
    print("llama a flush_traces() al acabar cada trabajo.")


if __name__ == "__main__":
    asyncio.run(main())