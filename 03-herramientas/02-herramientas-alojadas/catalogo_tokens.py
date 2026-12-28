import asyncio
from dataclasses import dataclass

from dotenv import load_dotenv
from agents import Agent, Runner, ToolSearchTool, function_tool

from ajustes import elegir_modelo

load_dotenv()

CATALOGO = [
    ("consultar_pedido", "Devuelve el estado de un pedido del cliente."),
    ("consultar_existencias", "Devuelve las unidades que quedan de un producto y talla."),
    ("consultar_politica", "Busca en las normas de la tienda sobre un tema."),
    ("registrar_devolucion", "Registra una devolución en el sistema de la tienda."),
    ("cambiar_direccion", "Cambia la dirección de envío de un pedido no enviado."),
    ("anular_pedido", "Anula un pedido que no se ha enviado todavía."),
    ("consultar_factura", "Devuelve la factura de un pedido ya cobrado."),
    ("reenviar_factura", "Envía de nuevo la factura al correo del cliente."),
    ("consultar_envio", "Devuelve la empresa de transporte y el seguimiento."),
    ("cambiar_talla", "Reserva un cambio de talla de un pedido entregado."),
    ("consultar_garantia", "Devuelve los meses de garantía de un producto."),
    ("abrir_incidencia", "Abre una incidencia de garantía para revisión."),
    ("consultar_tienda", "Devuelve el horario y la dirección de una tienda física."),
    ("consultar_catalogo", "Busca productos del catálogo por texto."),
    ("consultar_precio", "Devuelve el precio actual de un producto."),
    ("aplicar_descuento", "Aplica un código de descuento a un pedido abierto."),
    ("consultar_puntos", "Devuelve los puntos de fidelidad del cliente."),
    ("enviar_nota_almacen", "Escribe una nota al almacén sobre un pedido."),
    ("consultar_plazo_reembolso", "Devuelve cuándo llega el reembolso de un pedido."),
    ("escalar_a_persona", "Pasa la conversación a una persona de la tienda."),
]


@dataclass
class Caso:
    devolucion: bool


def herramienta(nombre, descripcion, **opciones):
    def cuerpo(texto: str) -> str:
        return ""
    return function_tool(
        cuerpo, name_override=nombre, description_override=descripcion, **opciones
    )


async def primera_peticion(herramientas, contexto=None):
    agente = Agent(
        name="Atención",
        instructions="Responde en español, en texto plano, en menos de 40 palabras.",
        model=elegir_modelo() or "gpt-6-luna",
        tools=herramientas,
    )
    resultado = await Runner.run(
        agente, "Hola, ¿a qué hora abre la tienda de Oviedo?", context=contexto
    )
    return resultado.raw_responses[0].usage.input_tokens


DEVOLUCION = {"registrar_devolucion", "cambiar_talla", "consultar_plazo_reembolso"}


async def main():
    una = [herramienta(*CATALOGO[0])]
    todas = [herramienta(n, d) for n, d in CATALOGO]
    activa = lambda contexto, agente: contexto.context.devolucion
    condicionales = [
        herramienta(n, d, is_enabled=activa) if n in DEVOLUCION else herramienta(n, d)
        for n, d in CATALOGO
    ]
    diferidas = [herramienta(n, d, defer_loading=True) for n, d in CATALOGO]

    print("Una herramienta:", await primera_peticion(una))
    print("Veinte herramientas:", await primera_peticion(todas))
    print("Tres solo con devolución, caso sin devolución:",
          await primera_peticion(condicionales, Caso(False)))
    print("Tres solo con devolución, caso con devolución:",
          await primera_peticion(condicionales, Caso(True)))
    print("Veinte diferidas con ToolSearchTool:",
          await primera_peticion(diferidas + [ToolSearchTool()]))


if __name__ == "__main__":
    asyncio.run(main())
