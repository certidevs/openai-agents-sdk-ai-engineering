import asyncio

from agents import Agent, RunConfig, Runner, ToolTimeoutError
from agents.decorators import tool
from agents.testing import ScriptedModel, assistant_message, function_call


@tool(timeout=0.05)
async def envio_por_defecto(pedido_id: str) -> str:
    """Consulta el transportista con timeout por defecto."""
    await asyncio.Event().wait()
    return "Entregado"


@tool(timeout=0.05, timeout_behavior="raise_exception")
async def envio_estricto(pedido_id: str) -> str:
    """Consulta el transportista propagando ToolTimeoutError."""
    await asyncio.Event().wait()
    return "Entregado"


config = RunConfig(tracing_disabled=True)
modelo_def = ScriptedModel(
    [
        [function_call("envio_por_defecto", {"pedido_id": "56128"}, call_id="t1")],
        [assistant_message("El transportista no respondió a tiempo.")],
    ]
)
Runner.run_sync(
    Agent(name="A", model=modelo_def, tools=[envio_por_defecto]),
    "¿Dónde va?",
    run_config=config,
)
print("error_as_result:", modelo_def.last_call.input[-1]["output"])

modelo_est = ScriptedModel(
    [[function_call("envio_estricto", {"pedido_id": "56128"}, call_id="t2")]]
)
try:
    Runner.run_sync(
        Agent(name="A", model=modelo_est, tools=[envio_estricto]),
        "¿Dónde va?",
        run_config=config,
    )
except ToolTimeoutError as error:
    print()
    print("raise_exception:", error.tool_name, "|", error.timeout_seconds, "s")
