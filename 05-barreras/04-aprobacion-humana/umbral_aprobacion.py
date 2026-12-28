import json

from agents import Agent, RunConfig, RunState, Runner
from agents.decorators import tool
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
PAGOS: list[tuple[str, float]] = []
UMBRAL = 100
PENDIENTES: list[tuple[RunState, list]] = []
IMPORTES_DE_LA_TIENDA = {"56129": 28.90, "56128": 153.85}


async def solo_si_supera_umbral(ctx, args, call_id) -> bool:
    pedido_id = str(args.get("pedido_id", ""))
    importe_real = IMPORTES_DE_LA_TIENDA.get(pedido_id)
    return importe_real is None or importe_real > UMBRAL


@tool(needs_approval=solo_si_supera_umbral)
def reembolsar_umbral(pedido_id: str, importe: float) -> str:
    """Reembolsa un pedido y pide revisión si supera el umbral."""
    importe_real = IMPORTES_DE_LA_TIENDA[pedido_id]
    if round(float(importe), 2) != importe_real:
        raise ValueError("El importe no coincide con los datos de la tienda.")
    PAGOS.append((pedido_id, importe_real))
    return f"Reembolsados {importe_real:.2f} € en {pedido_id}."


agente = Agent(
    name="Devoluciones",
    instructions="Usa reembolsar_umbral para cada solicitud. Responde en una frase.",
    model=elegir_modelo() or "gpt-6-luna",
    tools=[reembolsar_umbral],
)
config = RunConfig(tracing_disabled=True)
for texto in [
    "Reembolsa 28,90 € por devolver todos los artículos del pedido 56129.",
    "Reembolsa 153,85 € por devolver todos los artículos del pedido 56128.",
]:
    res = Runner.run_sync(agente, texto, max_turns=4, run_config=config)
    print(texto, "| Revisión pendiente:", bool(res.interruptions))
    if res.interruptions:
        PENDIENTES.append((res.to_state(), res.interruptions))
    print()
print("Pagos ejecutados sin pausa:", PAGOS)
