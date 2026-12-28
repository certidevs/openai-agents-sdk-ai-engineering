import asyncio
import sys
from pathlib import Path

from agents import RunConfig, RunState, Runner

from sistema_devoluciones import DEVOLUCIONES, agente


async def main() -> None:
    decision = sys.argv[1]
    solicitud = Path("pausa.txt")
    usada = solicitud.with_suffix(".usada")
    solicitud.rename(usada)
    texto = usada.read_text(encoding="utf-8")
    estado = await RunState.from_string(agente, texto)
    for item in estado.get_interruptions():
        if decision == "aprobar":
            estado.approve(item)
        else:
            estado.reject(
                item,
                rejection_message=(
                    "Rechazado: devolución no registrada. "
                    "La suela tiene marcas de uso en la calle."
                ),
            )
    resultado = await Runner.run(
        agente, estado, max_turns=4, run_config=RunConfig(tracing_disabled=True)
    )
    print("Decisión:", decision)
    print("Respuesta:", resultado.final_output)
    print()
    resumen = [(pedido_id, importe) for pedido_id, importe, _ in DEVOLUCIONES]
    print("Devoluciones registradas:", resumen)


asyncio.run(main())
