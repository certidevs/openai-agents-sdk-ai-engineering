from agents import Agent, RunConfig, Runner
from dotenv import load_dotenv

from ajustes import elegir_modelo
from herramientas import consultar_pedido

load_dotenv()
agente = Agent(
    name="Atención",
    instructions=(
        "Consulta el pedido y responde con el estado en texto plano, "
        "sin Markdown."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[consultar_pedido],
)
resultado = Runner.run_sync(
    agente,
    "¿Dónde está el pedido 56233?",
    run_config=RunConfig(tracing_disabled=True),
)
for elemento in resultado.new_items:
    if type(elemento).__name__ == "ToolCallOutputItem":
        print("Dato leído:", elemento.output)
print("Respuesta:", resultado.final_output)
