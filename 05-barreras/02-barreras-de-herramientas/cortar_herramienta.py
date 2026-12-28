import json

from agents import (
    Agent,
    RunConfig,
    Runner,
    ToolGuardrailFunctionOutput,
    ToolInputGuardrailTripwireTriggered,
)
from agents.decorators import tool, tool_input_guardrail
from agents.testing import ScriptedModel, function_call


@tool_input_guardrail
def prohibir_mas_de_100(datos) -> ToolGuardrailFunctionOutput:
    args = json.loads(datos.context.tool_arguments or "{}")
    if float(args.get("importe", 0)) > 100:
        return ToolGuardrailFunctionOutput.raise_exception(output_info={"motivo": "tope"})
    return ToolGuardrailFunctionOutput.allow()


@tool(tool_input_guardrails=[prohibir_mas_de_100])
def reembolsar_estricto(pedido_id: str, importe: float) -> str:
    """Reembolsa un pedido."""
    return f"Reembolso {importe:.2f} € en {pedido_id}."


modelo = ScriptedModel(
    [
        [
            function_call(
                "reembolsar_estricto",
                {"pedido_id": "56128", "importe": 153.85},
                call_id="c1",
            )
        ]
    ]
)
agente = Agent(name="Devoluciones", model=modelo, tools=[reembolsar_estricto])
try:
    Runner.run_sync(agente, "Reembolsa", run_config=RunConfig(tracing_disabled=True))
except ToolInputGuardrailTripwireTriggered as error:
    print("Excepción:", type(error).__name__)
    print()
    print("Detalle:", error.output.output_info)
