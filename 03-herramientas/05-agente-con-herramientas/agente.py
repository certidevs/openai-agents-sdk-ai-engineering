from agents import Agent

from ajustes import elegir_modelo
from tienda import (
    consultar_existencias,
    consultar_pedido,
    consultar_politica,
    registrar_devolucion,
)

INSTRUCCIONES = (
    "Eres el agente Devoluciones de la tienda Brújula. "
    "Hoy es viernes 2 de enero de 2026. "
    "Responde en español, en texto plano y en menos de 60 palabras. "
    "Consulta las herramientas para pedidos, existencias y normas. "
    "No prometas nada que las herramientas no puedan hacer. "
    "Si registras una devolución, aclara que solo registraste la solicitud. "
    "No digas que está aprobada ni que se ha hecho un reembolso. "
    "No pongas los estados entre comillas."
)


def crear_agente() -> Agent:
    return Agent(
        name="Devoluciones",
        instructions=INSTRUCCIONES,
        model=elegir_modelo() or "gpt-6-luna",
        tools=[
            consultar_pedido,
            consultar_existencias,
            consultar_politica,
            registrar_devolucion,
        ],
    )
