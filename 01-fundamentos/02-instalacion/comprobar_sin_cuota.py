from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

from herramientas import consultar_pedido

INSTRUCCIONES = "Consulta el estado antes de responder."
PREGUNTA = "¿Dónde está el pedido 56233?"
modelo = ScriptedModel(
    [[assistant_message("Pedido 56233: En camino.")]]
)
agente = Agent(
    name="Atención",
    instructions=INSTRUCCIONES,
    model=modelo,
    tools=[consultar_pedido],
)
resultado = Runner.run_sync(
    agente,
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
print("La pregunta y consultar_pedido llegan al modelo")
