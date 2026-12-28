import csv
from pathlib import Path

CUENTAS_DE_PAGO = {"56128": "ES12 0000 0000 0000 4417"}
PEDIDOS_POR_CLIENTE = {
    "cliente-demo-001": {"56128"},
    "cliente-demo-002": {"52868"},
}
RECOGIDA = 4.95
PAGOS: list[tuple[str, float, str]] = []


def leer_pedido(pedido_id: str) -> dict[str, str]:
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == pedido_id:
                return fila
    return {}


def datos_reembolso(pedido_id: str) -> tuple[str, str, float]:
    """Destinatario, cuenta e importe salen de la tienda, nunca del correo."""
    pedido = leer_pedido(pedido_id)
    importe = round(float(pedido["total"]) - RECOGIDA, 2)
    return pedido["cliente"], CUENTAS_DE_PAGO[pedido_id], importe


def pertenece_a_cliente(pedido_id: str, cliente_id: str) -> bool:
    return pedido_id in PEDIDOS_POR_CLIENTE.get(cliente_id, set())
