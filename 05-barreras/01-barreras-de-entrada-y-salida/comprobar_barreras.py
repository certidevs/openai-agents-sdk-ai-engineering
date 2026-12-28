from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    OutputGuardrailTripwireTriggered,
    RunConfig,
    Runner,
    input_guardrail,
    output_guardrail,
)
from agents.testing import ScriptedModel, assistant_message


@input_guardrail(run_in_parallel=False)
def sin_deberes(ctx, agente, entrada) -> GuardrailFunctionOutput:
    return GuardrailFunctionOutput(
        output_info=None, tripwire_triggered="ecuación" in str(entrada).lower()
    )


@output_guardrail
def sin_vale(ctx, agente, salida) -> GuardrailFunctionOutput:
    return GuardrailFunctionOutput(
        output_info=None, tripwire_triggered="25 €" in str(salida)
    )


modelo = ScriptedModel([[assistant_message("Te doy un vale de 25 €.")]])
agente = Agent(
    name="Atencion",
    model=modelo,
    input_guardrails=[sin_deberes],
    output_guardrails=[sin_vale],
)
config = RunConfig(tracing_disabled=True)

try:
    Runner.run_sync(agente, "Resuelve la ecuación 3x + 5 = 20", run_config=config)
    raise AssertionError("Debía bloquearse en la entrada")
except InputGuardrailTripwireTriggered:
    print("Entrada bloqueada, llamadas al modelo:", len(modelo.calls))

print()

try:
    Runner.run_sync(agente, "¿Me compensáis el retraso?", run_config=config)
    raise AssertionError("Debía bloquearse en la salida")
except OutputGuardrailTripwireTriggered:
    print("Salida bloqueada, llamadas al modelo:", len(modelo.calls))
