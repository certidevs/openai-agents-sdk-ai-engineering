from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

from sistema import consultar_existencias

CONFIG = RunConfig(tracing_disabled=True)

modelo_devoluciones = ScriptedModel([[assistant_message("Devoluciones")]])
devoluciones = Agent(
    name="Devoluciones",
    instructions="Responde solo con el nombre Devoluciones.",
    model=modelo_devoluciones,
)
modelo_recepcion = ScriptedModel(
    [[function_call("transfer_to_devoluciones", {}, call_id="ruta-1")]]
)
recepcion = Agent(
    name="Recepcion",
    instructions="Deriva las devoluciones al agente Devoluciones.",
    model=modelo_recepcion,
    handoffs=[devoluciones],
)
resultado = Runner.run_sync(
    recepcion,
    "Quiero devolver el pedido 56128.",
    run_config=CONFIG,
)
assert resultado.last_agent.name == "Devoluciones"
modelo_recepcion.assert_complete()
modelo_devoluciones.assert_complete()

modelo_atencion = ScriptedModel(
    [
        [
            function_call(
                "consultar_existencias",
                {"producto": "Botas Aneto", "talla": "42"},
                call_id="stock-1",
            )
        ],
        [assistant_message("AREA: Tienda")],
    ]
)
atencion = Agent(
    name="Atencion",
    instructions="Consulta existencias y empieza con AREA: Tienda.",
    model=modelo_atencion,
    tools=[consultar_existencias],
)
resultado_unico = Runner.run_sync(
    atencion,
    "¿Hay Botas Aneto en talla 42?",
    run_config=CONFIG,
)
assert resultado_unico.final_output.startswith("AREA: Tienda")
modelo_atencion.assert_complete()
print("ScriptedModel: Devoluciones transfiere y Atencion consulta stock sin API")
