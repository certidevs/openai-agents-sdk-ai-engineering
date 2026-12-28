from agents.decorators import tool

from datos_tienda import consultar_estado


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Lee el estado registrado de un pedido de Brújula."""
    return consultar_estado(pedido_id)
