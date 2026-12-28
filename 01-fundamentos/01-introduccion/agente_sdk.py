from dotenv import load_dotenv
from agents import Agent, RunConfig, Runner
from agents.decorators import tool

from datos_tienda import consultar_estado

load_dotenv()
INSTRUCCIONES = "Consulta el pedido antes de decir su estado."
PREGUNTA = "¿Dónde está el pedido 56233?"


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Lee el estado de un pedido de Brújula."""
    return consultar_estado(pedido_id)


agente = Agent(
    name="Atención",
    instructions=INSTRUCCIONES,
    model="gpt-6-luna",
    tools=[consultar_pedido],
)

if __name__ == "__main__":
    resultado = Runner.run_sync(
        agente, PREGUNTA, run_config=RunConfig(tracing_disabled=True)
    )
    print("Respuesta final:", resultado.final_output)
    print("Resultado:", type(resultado).__name__)
    print("Agente final:", resultado.last_agent.name)
    for turno, llamada in enumerate(resultado.raw_responses, start=1):
        uso = llamada.usage
        print(
            "Turno", turno, "|", uso.input_tokens, "entrada,",
            uso.output_tokens, "salida"
        )
    print()
    for elemento in resultado.new_items:
        print(type(elemento).__name__)
