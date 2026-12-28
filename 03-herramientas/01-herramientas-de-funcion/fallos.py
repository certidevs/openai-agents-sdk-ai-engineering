from dotenv import load_dotenv
from agents import Agent, RunContextWrapper, Runner, UserError
from agents.decorators import tool

from ajustes import elegir_modelo
from pedidos import Cliente

load_dotenv()


def consultar_transportista(pedido_id: str) -> str:
    """Devuelve la empresa de transporte de un pedido.

    Args:
        pedido_id: Número del pedido, por ejemplo 56128.
    """
    raise ConnectionError("sin conexión con el servicio de transporte")


def aviso_amable(contexto: RunContextWrapper[Cliente], error: Exception) -> str:
    print("Error interno, solo para el programa:", error)
    return "El sistema de transporte no responde ahora. Prueba más tarde."


PRUEBAS = {
    "por defecto": tool(consultar_transportista),
    "aviso propio": tool(
        consultar_transportista, failure_error_function=aviso_amable
    ),
    "sin capturar": tool(
        consultar_transportista, failure_error_function=None
    ),
}
PREGUNTA = "¿Qué empresa de transporte lleva el pedido 56128?"

for nombre, herramienta in PRUEBAS.items():
    agente = Agent(
        name="Devoluciones",
        instructions=(
            "Eres la atención al cliente de la tienda Brújula. "
            "Responde en español, en texto plano."
        ),
        model=elegir_modelo() or "gpt-6-luna",
        tools=[herramienta],
    )
    try:
        resultado = Runner.run_sync(agente, PREGUNTA, context=Cliente("Sofía Marín"))
        print(f"{nombre}: {resultado.final_output}")
    except UserError as error:
        print(f"{nombre}: la ejecución se ha parado con {type(error).__name__}: {error}")
