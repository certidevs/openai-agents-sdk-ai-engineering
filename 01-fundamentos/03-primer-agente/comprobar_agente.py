from agents import RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

from probar_devoluciones import MENSAJES, crear_agente, instrucciones

pregunta = MENSAJES[1][1]
modelo = ScriptedModel(
    [[assistant_message("La política no fija ese plazo. Lo revisará una persona.")]]
)
agente = crear_agente("ajustada", modelo=modelo)
resultado = Runner.run_sync(
    agente,
    pregunta,
    run_config=RunConfig(tracing_disabled=True),
)
llamada = modelo.last_call
assert llamada.system_instructions == instrucciones("ajustada")
assert llamada.input[-1]["content"] == pregunta
assert [herramienta.name for herramienta in llamada.tools] == [
    "consultar_pedido"
]
assert resultado.final_output.startswith("La política no fija ese plazo")
print("La política, el mensaje y consultar_pedido llegan al modelo")
print("Herramientas disponibles:", ", ".join(
    herramienta.name for herramienta in llamada.tools
))
print()
print("Herramientas de escritura: ninguna")
