import asyncio

from agents import Agent, RunConfig, Runner
from agents.decorators import tool
from agents.testing import ScriptedModel, function_call

SECRETO = "sk_prueba_1234"


@tool(needs_approval=True)
def reembolsar(pedido_id: str, importe: float) -> str:
    """Devuelve el dinero de un pedido."""
    return "Reembolso hecho."


async def guardar_estado(contexto: dict) -> str:
    argumentos = {"pedido_id": "56128", "importe": 153.85}
    modelo = ScriptedModel([[function_call("reembolsar", argumentos, call_id="c1")]])
    agente = Agent(name="Devoluciones", model=modelo, tools=[reembolsar])
    config = RunConfig(tracing_disabled=True)
    pausa = await Runner.run(agente, "Devuelve", context=contexto, run_config=config)
    return pausa.to_state().to_string()


async def main():
    con_clave = {"tienda": "Brújula", "clave_pasarela": SECRETO}
    for contexto in (con_clave, {"tienda": "Brújula"}):
        texto = await guardar_estado(contexto)
        print(f"Contexto {list(contexto)}: clave dentro = {SECRETO in texto}")
    print("Pedido e importe dentro:", "56128" in texto and "153.85" in texto)


asyncio.run(main())
