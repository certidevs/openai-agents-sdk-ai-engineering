from dotenv import load_dotenv
from pydantic import BaseModel

from agents import (
    Agent,
    GuardrailFunctionOutput,
    ModelSettings,
    RunConfig,
    Runner,
    input_guardrail,
)
from agents.decorators import tool
from agents.testing import ScriptedModel, assistant_message, function_call

from ajustes import elegir_modelo

load_dotenv()
CONFIG = RunConfig(tracing_disabled=True)


class EstadoPedido(BaseModel):
    estado: str
    plazo_dias: int


@tool
def consultar(pedido_id: str) -> str:
    """Consulta un pedido."""
    return "sin datos"


@tool(failure_error_function=None)
def consultar_rota(pedido_id: str) -> str:
    """Simula un fallo de base de datos que sí se propaga."""
    raise RuntimeError("base de datos caída")


@input_guardrail(run_in_parallel=False)
def sin_deberes(ctx, agente, entrada) -> GuardrailFunctionOutput:
    return GuardrailFunctionOutput(
        output_info="fuera de alcance",
        tripwire_triggered="ecuación" in str(entrada),
    )


def probar(nombre: str, agente: Agent, mensaje: str, max_turns: int = 3) -> None:
    try:
        Runner.run_sync(agente, mensaje, max_turns=max_turns, run_config=CONFIG)
    except Exception as error:
        run_data = getattr(error, "run_data", None) is not None
        print(f"{nombre}: {type(error).__name__} | run_data={run_data}")


pasos_bucle = [
    [function_call("consultar", {"pedido_id": "56128"}, call_id=f"c{n}")]
    for n in range(3)
]
bucle = ScriptedModel(pasos_bucle)
probar("1. Turnos", Agent(name="A", model=bucle, tools=[consultar]), "56128", 3)
print()

rota = ScriptedModel(
    [[function_call("consultar_rota", {"pedido_id": "56128"}, call_id="r1")]]
)
probar("2. Herramienta", Agent(name="A", model=rota, tools=[consultar_rota]), "56128")
print()

lento = Agent(
    name="A",
    model=elegir_modelo() or "gpt-6-luna",
    model_settings=ModelSettings(timeout=0.01),
)
probar("3. Tiempo", lento, "¿Cuál es el plazo de devolución?", 1)
print()

invalida = ScriptedModel([[assistant_message('{"estado": "ok"}')]])
probar("4. Salida", Agent(name="A", model=invalida, output_type=EstadoPedido), "56128")
print()

bloqueada = Agent(name="A", model=ScriptedModel([]), input_guardrails=[sin_deberes])
probar("5. Barrera", bloqueada, "Resuelve la ecuación 3x + 5 = 20")
