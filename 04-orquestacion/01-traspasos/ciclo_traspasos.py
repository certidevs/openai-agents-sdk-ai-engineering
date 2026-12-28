from agents import Agent, RunConfig, Runner
from agents.exceptions import MaxTurnsExceeded
from agents.testing import ScriptedModel, function_call

modelo_recepcion = ScriptedModel(
    [
        [function_call("transfer_to_devoluciones", {}, call_id="r1")],
        [function_call("transfer_to_devoluciones", {}, call_id="r2")],
    ]
)
modelo_devoluciones = ScriptedModel(
    [[function_call("transfer_to_recepcion", {}, call_id="d1")]]
)
recepcion = Agent(
    name="Recepcion",
    instructions="Deriva a Devoluciones.",
    model=modelo_recepcion,
)
devoluciones = Agent(
    name="Devoluciones",
    instructions="Deriva a Recepcion.",
    model=modelo_devoluciones,
)
recepcion.handoffs = [devoluciones]
devoluciones.handoffs = [recepcion]
try:
    Runner.run_sync(
        recepcion,
        "Quiero devolver el pedido 56128.",
        max_turns=3,
        run_config=RunConfig(tracing_disabled=True),
    )
except MaxTurnsExceeded as error:
    print(type(error).__name__)
    print("Llamadas al modelo:", len(error.run_data.raw_responses))
    print("Recorrido: Recepcion, Devoluciones y Recepcion")
