from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

modelo_recepcion = ScriptedModel(
    [[function_call("transfer_to_devoluciones", {}, call_id="c1")]]
)
modelo_devoluciones = ScriptedModel(
    [[assistant_message("El primer cambio de talla no tiene coste.")]]
)
devoluciones = Agent(name="Devoluciones", model=modelo_devoluciones)
recepcion = Agent(
    name="Recepcion",
    model=modelo_recepcion,
    handoffs=[devoluciones],
)
resultado = Runner.run_sync(
    recepcion,
    "Quiero cambiar la talla del pedido 56128.",
    run_config=RunConfig(tracing_disabled=True),
)
assert resultado.last_agent.name == "Devoluciones"
modelo_recepcion.assert_complete()
modelo_devoluciones.assert_complete()
print("transfer_to_devoluciones deja el turno en Devoluciones")
