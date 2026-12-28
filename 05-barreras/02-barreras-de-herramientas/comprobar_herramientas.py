from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

from proteger_herramientas import EJECUCIONES, ficha_cliente, registrar_reembolso

EJECUCIONES.clear()
config = RunConfig(tracing_disabled=True)

modelo_alto = ScriptedModel(
    [
        [
            function_call(
                "registrar_reembolso",
                {"pedido_id": "56128", "importe": 153.85},
                call_id="c1",
            )
        ],
        [assistant_message("No puedo reembolsar más de 100 €.")],
    ]
)
Runner.run_sync(
    Agent(name="Devoluciones", model=modelo_alto, tools=[registrar_reembolso]),
    "Reembolsa 153,85 €",
    run_config=config,
)
rechazo = modelo_alto.last_call.input[-1]["output"]
assert "supera el límite" in rechazo
assert EJECUCIONES == []
print("Importe alto visto por modelo:", rechazo)

modelo_tel = ScriptedModel(
    [
        [function_call("ficha_cliente", {"pedido_id": "56128"}, call_id="c2")],
        [assistant_message("Teléfono oculto.")],
    ]
)
Runner.run_sync(
    Agent(name="Devoluciones", model=modelo_tel, tools=[ficha_cliente]),
    "Dame la ficha",
    run_config=config,
)
ficha = modelo_tel.last_call.input[-1]["output"]
assert "[teléfono oculto]" in ficha
assert "600 123 456" not in ficha
print("Ficha vista por modelo:", ficha)
print("Ejecuciones reales:", EJECUCIONES)
