import asyncio

from dotenv import load_dotenv
from agents import Agent, Runner, RunContextWrapper
from agents.decorators import tool

from ajustes import elegir_modelo
from pedidos import Cliente, PEDIDOS, consultar_pedido, estado_de

load_dotenv()


@tool(name_override="consultar_pedido")
def sin_descripcion(contexto: RunContextWrapper[Cliente], pedido_id: str) -> str:
    """Pedidos."""
    return estado_de(contexto.context, pedido_id)


MENSAJES = [
    ("56128", "Hola, ¿cuándo llega el pedido 56128? Lo necesito antes del viernes."),
    ("56266", "¿Cómo va el pedido 56266? Quiero saber si ya está preparado."),
    ("56271", "Buenas, el pedido 56271 ¿ya está en camino?"),
    ("56135", "Mi pedido 56135 sigue sin llegar. ¿En qué estado está?"),
    ("56145", "¿Me podéis decir dónde está el envío del pedido 56145?"),
    ("", "¿Dónde está mi paquete? Me dijeron que salía ayer."),
    ("", "Quiero saber si ya han enviado lo que compré la semana pasada."),
    ("", "¿Cómo va mi pedido? Son unas botas."),
    ("", "No me ha llegado nada todavía. ¿Qué pasa con mi envío?"),
    ("", "¿Ya está preparado el pedido de mi hija?"),
]
CON_NUMERO = 5


def agente(herramienta):
    return Agent(
        name="Devoluciones",
        instructions=(
            "Eres la atención al cliente de la tienda Brújula. "
            "Responde en español, en texto plano."
        ),
        model=elegir_modelo() or "gpt-6-luna",
        tools=[herramienta],
    )


async def llamadas(ag, mensaje, cliente):
    resultado = await Runner.run(ag, mensaje, context=cliente)
    return sum(1 for i in resultado.new_items if type(i).__name__ == "ToolCallItem")


async def main():
    tareas = []
    for numero, mensaje in MENSAJES:
        cliente = Cliente(PEDIDOS.loc[numero]["cliente"]) if numero else Cliente("")
        for herramienta in (sin_descripcion, consultar_pedido):
            for _ in range(3):
                tareas.append(llamadas(agente(herramienta), mensaje, cliente))
    cuentas = await asyncio.gather(*tareas)
    for indice, nombre in enumerate(("Sin descripción", "Con descripción")):
        filas = [
            cuentas[(i * 2 + indice) * 3:(i * 2 + indice + 1) * 3]
            for i in range(len(MENSAJES))
        ]
        con = sum(sum(1 for n in f if n) for f in filas[:CON_NUMERO])
        sin = sum(sum(1 for n in f if n) for f in filas[CON_NUMERO:])
        total = 3 * (len(MENSAJES) - CON_NUMERO)
        resumen = f"con número, {con} de {3 * CON_NUMERO}"
        resumen += f" y sin número, {sin} de {total}"
        print(f"{nombre}: {resumen}")


if __name__ == "__main__":
    asyncio.run(main())
