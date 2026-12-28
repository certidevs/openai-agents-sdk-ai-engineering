from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

from sistema_devoluciones import DEVOLUCIONES, registrar_devolucion


def probar(decision: str) -> None:
    DEVOLUCIONES.clear()
    modelo = ScriptedModel(
        [
            [
                function_call(
                    "registrar_devolucion",
                    {"pedido_id": "56128", "importe": 153.85, "motivo": "talla"},
                    call_id="c1",
                )
            ],
            [assistant_message("Decisión procesada.")],
        ]
    )
    agente = Agent(name="Devoluciones", model=modelo, tools=[registrar_devolucion])
    config = RunConfig(tracing_disabled=True)
    pausa = Runner.run_sync(agente, "Devuelve el 56128", run_config=config)
    assert pausa.final_output is None
    estado = pausa.to_state()
    for item in pausa.interruptions:
        if decision == "aprobar":
            estado.approve(item)
        else:
            estado.reject(item, rejection_message="Rechazado: sin efecto.")
    Runner.run_sync(agente, estado, run_config=config)
    print("Aprobación:", decision, "| Devoluciones:", DEVOLUCIONES)


probar("aprobar")
print()
probar("rechazar")
