from agents import Agent, RunConfig, Runner
from agents.decorators import tool
from agents.exceptions import MaxTurnsExceeded
from agents.testing import ScriptedModel, function_call


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Lee el estado de un pedido."""
    return f"Pedido {pedido_id}: En camino."


modelo = ScriptedModel(
    [
        [
            function_call(
                "consultar_pedido",
                {"pedido_id": "56233"},
                call_id=f"consulta_{turno}",
            )
        ]
        for turno in range(5)
    ]
)
agente_prueba = Agent(
    name="Devoluciones",
    instructions="Consulta el pedido antes de responder.",
    model=modelo,
    tools=[consultar_pedido],
)

try:
    Runner.run_sync(
        agente_prueba,
        "¿Dónde está el pedido 56233?",
        max_turns=3,
        run_config=RunConfig(tracing_disabled=True),
    )
except MaxTurnsExceeded as error:
    datos = error.run_data
    print(type(error).__name__ + ":", error)
    print()
    print("Entrada guardada:", datos.input)
    print()
    print("Último agente:", datos.last_agent.name)
    print("Respuestas guardadas:", len(datos.raw_responses))
    print()
    nombres = [type(elemento).__name__ for elemento in datos.new_items]
    print("Elementos parciales:", nombres)
