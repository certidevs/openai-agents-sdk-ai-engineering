import pandas as pd
from mcp.server import MCPServer

PEDIDOS = pd.read_csv("datos/pedidos.csv", dtype={"pedido_id": str}).set_index("pedido_id")
EXISTENCIAS = pd.read_csv("datos/existencias.csv")

servidor = MCPServer("pedidos-brujula")


def _pedido(pedido_id: str):
    return PEDIDOS.loc[pedido_id] if pedido_id in PEDIDOS.index else None


@servidor.tool()
def consultar_pedido(pedido_id: str) -> str:
    """Devuelve el estado y la fecha de un pedido por su número."""
    pedido = _pedido(pedido_id)
    if pedido is None:
        return f"El pedido {pedido_id} no existe."
    return f"Pedido {pedido_id}: {pedido['estado']}, realizado el {pedido['fecha']}."


@servidor.tool()
def consultar_envio(pedido_id: str) -> str:
    """Devuelve el canal y la ciudad de envío de un pedido."""
    pedido = _pedido(pedido_id)
    if pedido is None:
        return f"El pedido {pedido_id} no existe."
    return f"Pedido {pedido_id}: canal {pedido['canal']}, ciudad {pedido['ciudad']}."


@servidor.tool()
def consultar_factura(pedido_id: str) -> str:
    """Devuelve el importe total de un pedido."""
    pedido = _pedido(pedido_id)
    if pedido is None:
        return f"El pedido {pedido_id} no existe."
    return f"Pedido {pedido_id}: total {pedido['total']} euros."


@servidor.tool()
def consultar_existencias(producto: str, talla: str) -> str:
    """Devuelve las unidades que quedan de un producto y una talla."""
    fila = EXISTENCIAS[
        (EXISTENCIAS["producto"] == producto)
        & (EXISTENCIAS["talla"].astype(str) == talla)
    ]
    if fila.empty:
        return f"No hay registro de {producto}, talla {talla}."
    return f"{producto}, talla {talla}: {int(fila.iloc[0]['unidades'])} unidades."


@servidor.tool()
def anular_pedido(pedido_id: str) -> str:
    """Anula un pedido. En este ejemplo no escribe nada en ningún sistema."""
    return f"Pedido {pedido_id} anulado (simulado)."


@servidor.tool()
def cambiar_direccion(pedido_id: str, direccion: str) -> str:
    """Cambia la dirección de envío de un pedido. En este ejemplo no escribe nada."""
    return f"Dirección del pedido {pedido_id} cambiada a {direccion} (simulada)."


if __name__ == "__main__":
    servidor.run(transport="stdio")
