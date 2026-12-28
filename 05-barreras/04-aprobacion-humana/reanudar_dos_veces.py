import asyncio
from pathlib import Path

from agents import RunConfig, RunState, Runner

from sistema_devoluciones import DEVOLUCIONES, agente


async def aprobar_y_reanudar(texto: str) -> None:
    estado = await RunState.from_string(agente, texto)
    for item in estado.get_interruptions():
        estado.approve(item)
    config = RunConfig(tracing_disabled=True)
    await Runner.run(agente, estado, max_turns=4, run_config=config)


def consumir(solicitud: Path) -> str:
    """Marca la solicitud como usada y devuelve el estado. Solo funciona una vez."""
    usada = solicitud.with_suffix(".usada")
    solicitud.rename(usada)
    return usada.read_text(encoding="utf-8")


def registradas() -> list[tuple[str, float]]:
    return [(pedido_id, importe) for pedido_id, importe, _ in DEVOLUCIONES]


async def main() -> None:
    texto = Path("pausa.txt").read_text(encoding="utf-8")
    for _ in range(2):
        await aprobar_y_reanudar(texto)
    print("Sin marcar la solicitud:", registradas())

    DEVOLUCIONES.clear()
    for intento in (1, 2):
        try:
            texto = consumir(Path("pausa.txt"))
        except FileNotFoundError:
            print(f"Intento {intento}: esta solicitud ya se usó")
            continue
        await aprobar_y_reanudar(texto)
    print("Marcándola antes de reanudar:", registradas())


asyncio.run(main())
