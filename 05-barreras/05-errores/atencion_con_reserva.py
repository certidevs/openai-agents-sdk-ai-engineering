from agents import (
    Agent,
    AgentsException,
    ModelTimeoutError,
    RunConfig,
    RunErrorHandlerResult,
    Runner,
)
from agents.decorators import tool
from agents.testing import ModelStep, ScriptedModel, function_call

RESERVA = (
    "Ahora mismo no puedo completar tu consulta. "
    "El equipo de atención debe revisar el caso."
)
CASOS_PENDIENTES: list[str] = []


@tool
def consultar(pedido_id: str) -> str:
    """Consulta un pedido."""
    return "sin datos"


def sin_turnos(datos) -> RunErrorHandlerResult:
    CASOS_PENDIENTES.append("max_turns")
    return RunErrorHandlerResult(final_output=RESERVA, include_in_history=False)


def atender(agente: Agent, mensaje: str) -> str:
    try:
        res = Runner.run_sync(
            agente,
            mensaje,
            max_turns=3,
            run_config=RunConfig(tracing_disabled=True),
            error_handlers={"max_turns": sin_turnos},
        )
        return str(res.final_output)
    except AgentsException as error:
        print()
        print("Registro interno:", type(error).__name__)
        CASOS_PENDIENTES.append(type(error).__name__)
        return RESERVA


pasos_bucle = [
    [function_call("consultar", {"pedido_id": "56128"}, call_id=f"c{n}")]
    for n in range(3)
]
bucle = ScriptedModel(pasos_bucle)
print("Caso turnos:", atender(Agent(name="A", model=bucle, tools=[consultar]), "56128"))
print()

tiempo = ScriptedModel([ModelStep.raise_error(ModelTimeoutError(15.0))])
agente_t = Agent(name="A", model=tiempo)
print("Caso tiempo:", atender(agente_t, "¿Dónde va el pedido 56128?"))
print("Casos pendientes:", CASOS_PENDIENTES)
