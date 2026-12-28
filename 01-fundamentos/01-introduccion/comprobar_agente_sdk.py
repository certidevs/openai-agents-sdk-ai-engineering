from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

from agente_sdk import INSTRUCCIONES, PREGUNTA, agente

modelo = ScriptedModel(
    [[assistant_message("Pedido 56233: En camino.")]]
)
agente_prueba = Agent(
    name=agente.name,
    instructions=INSTRUCCIONES,
    model=modelo,
    tools=agente.tools,
)
resultado = Runner.run_sync(
    agente_prueba,
    PREGUNTA,
    run_config=RunConfig(tracing_disabled=True),
)
llamada = modelo.last_call
assert llamada.system_instructions == INSTRUCCIONES
assert llamada.input[-1]["content"] == PREGUNTA
assert [herramienta.name for herramienta in llamada.tools] == [
    "consultar_pedido"
]
assert resultado.final_output == "Pedido 56233: En camino."
print("La pregunta y consultar_pedido llegan al agente")
