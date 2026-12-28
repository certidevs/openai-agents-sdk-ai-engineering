from agents import Agent, Runner, handoff, set_tracing_disabled
from agents.testing import ScriptedModel, assistant_message, function_call

set_tracing_disabled(True)

devoluciones = Agent(
    name="Devoluciones",
    instructions="Responde solo con el nombre Devoluciones.",
    model=ScriptedModel([[assistant_message("Devoluciones")]]),
)
recepcion = Agent(
    name="Recepcion",
    instructions="Deriva los cambios al agente Devoluciones.",
    model=ScriptedModel(
        [[function_call("transfer_to_devoluciones", "{}", call_id="ruta-1")]]
    ),
    handoffs=[handoff(devoluciones)],
)
resultado = Runner.run_sync(recepcion, "Quiero cambiar la talla.")
assert resultado.last_agent.name == "Devoluciones"
print("Ruta comprobada sin API:", resultado.last_agent.name)
