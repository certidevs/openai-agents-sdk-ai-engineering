from agents import Agent, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

from pedidos import Cliente, consultar_pedido

modelo = ScriptedModel([
    [function_call("consultar_pedido", {"pedido_id": "56128"}, call_id="c1")],
    [assistant_message("Tu pedido 56128 está entregado.")],
])
agente = Agent(name="Devoluciones", instructions="Responde en español.",
               model=modelo, tools=[consultar_pedido])

pregunta = "¿Dónde está el pedido 56128?"
resultado = Runner.run_sync(agente, pregunta, context=Cliente("Sofía Marín"))

llamada = next(i for i in resultado.new_items if type(i).__name__ == "ToolCallItem")
assert "56128" in llamada.raw_item.arguments
modelo.assert_complete()
print("Argumentos:", llamada.raw_item.arguments)
print("Lo que recibe el modelo:", modelo.last_call.input[-1]["output"])
print("Respuesta:", resultado.final_output)
