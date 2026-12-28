import asyncio

from agents import Agent, Runner, RunState
from agents.decorators import tool

from devoluciones import CONFIG, agente

PAGOS: list[float] = []


@tool(needs_approval=True)
def reembolsar(pedido_id: str, importe: float) -> str:
    """Devuelve el dinero de un pedido."""
    PAGOS.append(importe)
    return "Reembolso hecho."


ingenuo = Agent(
    name=agente.name,
    instructions=agente.instructions,
    model=agente.model,
    tools=[reembolsar],
)


async def pulsar_aprobar(guardado: str):
    estado = await RunState.from_string(ingenuo, guardado)
    estado.approve(estado.get_interruptions()[0])
    await Runner.run(ingenuo, estado, run_config=CONFIG)


async def main():
    pausa = await Runner.run(
        ingenuo, "Devuelve 153,85 € del pedido 56128.", run_config=CONFIG
    )
    guardado = pausa.to_state().to_string()
    await pulsar_aprobar(guardado)
    await pulsar_aprobar(guardado)
    print("Reembolsos hechos:", PAGOS)


asyncio.run(main())
