from dataclasses import dataclass

import pandas as pd
from agents import RunContextWrapper
from agents.decorators import tool

PEDIDOS = pd.read_csv("datos/pedidos.csv", dtype={"pedido_id": str}).set_index("pedido_id")


@dataclass
class Cliente:
    nombre: str


def estado_de(cliente: Cliente, pedido_id: str) -> str:
    if pedido_id not in PEDIDOS.index:
        return f"El pedido {pedido_id} no existe en la tienda."
    pedido = PEDIDOS.loc[pedido_id]
    if pedido["cliente"] != cliente.nombre:
        return f"El pedido {pedido_id} no está a nombre de este cliente."
    return f"Pedido {pedido_id}: {pedido['estado']}, realizado el {pedido['fecha']}."


@tool
def consultar_pedido(contexto: RunContextWrapper[Cliente], pedido_id: str) -> str:
    """Consulta el estado y la fecha de un pedido del cliente.

    Pídele el número si no aparece en el mensaje.

    Args:
        pedido_id: Número del pedido, por ejemplo 56128.
    """
    return estado_de(contexto.context, pedido_id)
