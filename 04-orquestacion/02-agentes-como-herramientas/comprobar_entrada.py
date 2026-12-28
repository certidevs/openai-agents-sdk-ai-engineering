from pydantic import BaseModel

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call


class CasoMinimo(BaseModel):
    pedido_id: str
    accion: str


class CasoCompleto(CasoMinimo):
    urgencia: str


def probar(nombre, tipo, argumentos, respuesta_interna, respuesta_principal):
    modelo_interno = ScriptedModel([[assistant_message(respuesta_interna)]])
    especialista = Agent(name="Devoluciones", model=modelo_interno)
    modelo_principal = ScriptedModel([
        [function_call("consultar_devoluciones", argumentos, call_id="c1")],
        [assistant_message(respuesta_principal)],
    ])
    principal = Agent(
        name="Recepcion",
        model=modelo_principal,
        tools=[especialista.as_tool(
            tool_name="consultar_devoluciones",
            tool_description="Consulta la operación solicitada.",
            parameters=tipo,
            include_input_schema=True,
        )],
    )
    resultado = Runner.run_sync(
        principal,
        "Quiero cambiar el pedido 56128 por una talla 42. Las necesito mañana.",
        run_config=RunConfig(tracing_disabled=True),
    )
    vio_urgencia = "mañana" in str(modelo_interno.last_call.input)
    assert resultado.last_agent.name == "Recepcion"
    assert vio_urgencia == ("urgencia" in argumentos)
    modelo_principal.assert_complete()
    modelo_interno.assert_complete()
    print(f"{nombre}: urgencia recibida = {vio_urgencia}")
    print(f"{nombre}: {resultado.final_output}")


probar(
    "Entrada mínima",
    CasoMinimo,
    {"pedido_id": "56128", "accion": "cambiar a talla 42"},
    "El plazo general de devolución es de 30 días.",
    "Tienes 30 días para devolverlo.",
)
probar(
    "Entrada completa",
    CasoCompleto,
    {
        "pedido_id": "56128",
        "accion": "cambiar a talla 42",
        "urgencia": "las necesita mañana",
    },
    "El primer cambio es gratuito. No puedo prometer que llegue mañana.",
    "El cambio es gratuito, pero no puedo asegurar la entrega para mañana.",
)
