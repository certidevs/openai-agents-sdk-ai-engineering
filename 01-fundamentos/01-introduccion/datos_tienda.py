import csv
from pathlib import Path


def consultar_estado(pedido_id: str) -> str:
    ruta = Path("datos/pedidos.csv")
    with ruta.open(encoding="utf-8") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {pedido['estado']}."
    return f"No existe el pedido {pedido_id}."
