import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from agents import RunContextWrapper
from agents.decorators import tool

PEDIDOS = pd.read_csv(
    "datos/pedidos.csv", dtype={"pedido_id": str}
).set_index("pedido_id")
EXISTENCIAS = pd.read_csv("datos/existencias.csv", dtype={"talla": str})
REGISTRO = Path("devoluciones.jsonl")
TEMAS_PERMITIDOS = {"devoluciones", "envios", "garantia", "calzado"}


@dataclass
class Cliente:
    nombre: str


def de_este_cliente(contexto, pedido_id: str) -> bool:
    if pedido_id not in PEDIDOS.index:
        return False
    return PEDIDOS.loc[pedido_id]["cliente"] == contexto.context.nombre


@tool
def consultar_pedido(contexto: RunContextWrapper[Cliente], pedido_id: str) -> str:
    """Devuelve el estado y la fecha de un pedido del cliente que pregunta.

    Args:
        pedido_id: Número del pedido tal como aparece en el mensaje.
    """
    if pedido_id not in PEDIDOS.index:
        return f"El pedido {pedido_id} no existe en la tienda."
    if not de_este_cliente(contexto, pedido_id):
        return f"El pedido {pedido_id} no está a nombre de este cliente."
    pedido = PEDIDOS.loc[pedido_id]
    return f"Pedido {pedido_id}: {pedido['estado']}, realizado el {pedido['fecha']}."


@tool
def consultar_existencias(producto: str, talla: str) -> str:
    """Devuelve las unidades que quedan de un producto en una talla.

    Args:
        producto: Nombre del producto tal como figura en la tienda,
            por ejemplo Botas Aneto.
        talla: Talla, por ejemplo 42 o M.
    """
    fila = EXISTENCIAS[
        (EXISTENCIAS["producto"] == producto) & (EXISTENCIAS["talla"] == talla)
    ]
    if fila.empty:
        return f"No hay registro de {producto} en la talla {talla}."
    unidades = int(fila.iloc[0]["unidades"])
    return f"{producto}, talla {talla}: {unidades} unidades."


@tool
def consultar_politica(tema: str) -> str:
    """Devuelve las normas de la tienda sobre un tema.

    Args:
        tema: Uno de estos: devoluciones, envios, garantia o calzado.
    """
    if tema not in TEMAS_PERMITIDOS:
        return f"No hay normas sobre {tema}."
    ruta = Path("datos/politicas") / f"{tema}.md"
    if not ruta.exists():
        return f"No hay normas sobre {tema}."
    return ruta.read_text(encoding="utf-8")


@tool
def registrar_devolucion(
    contexto: RunContextWrapper[Cliente], pedido_id: str, motivo: str
) -> str:
    """Registra la solicitud de devolución de un pedido del cliente que pregunta.

    Args:
        pedido_id: Número del pedido que se quiere devolver.
        motivo: Motivo que da el cliente, en una frase.
    """
    if not de_este_cliente(contexto, pedido_id):
        return (f"No registro la devolución: el pedido {pedido_id} "
                "no está a nombre de este cliente.")
    linea = {
        "pedido_id": pedido_id,
        "cliente": contexto.context.nombre,
        "motivo": motivo,
    }
    with REGISTRO.open("a", encoding="utf-8") as fichero:
        fichero.write(json.dumps(linea, ensure_ascii=False) + "\n")
    return f"Solicitud de devolución del pedido {pedido_id} registrada. Motivo: {motivo}."
