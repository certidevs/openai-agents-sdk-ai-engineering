import csv
from pathlib import Path
from agents import Agent, RunConfig, function_tool
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
MODELO = elegir_modelo() or "gpt-6-luna"
CONFIG = RunConfig(tracing_disabled=True)


@function_tool
def consultar_pedido(pedido_id: str) -> str:
    """Consulta estado, destino e importe en pedidos.csv."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return (
                    f"Pedido {pedido_id}: {pedido['estado']}, destino "
                    f"{pedido['ciudad']}, total {pedido['total']} €."
                )
    return f"No encuentro el pedido {pedido_id}."


@function_tool
def leer_politica_envios() -> str:
    """Lee las tarifas, plazos y cambios de pedidos."""
    return Path("datos/politicas/envios.md").read_text(encoding="utf-8")


@function_tool
def leer_politica_devoluciones() -> str:
    """Lee las reglas de cambio, devolución y reembolso."""
    return Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")


@function_tool
def leer_politica_garantia() -> str:
    """Lee las condiciones de garantía de la tienda."""
    return Path("datos/politicas/garantia.md").read_text(encoding="utf-8")


@function_tool
def consultar_existencias(producto: str, talla: str) -> str:
    """Busca unidades del producto y talla en existencias.csv."""
    with Path("datos/existencias.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            mismo_producto = producto.casefold() in fila["producto"].casefold()
            if mismo_producto and fila["talla"] == talla:
                return f"{fila['producto']} talla {talla}: {fila['unidades']} unidades."
    return f"No encuentro {producto} en la talla {talla}."


@function_tool
def consultar_producto(producto: str) -> str:
    """Busca categoría y precio del catálogo en productos.csv."""
    with Path("datos/productos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if producto.casefold() in fila["producto"].casefold():
                return f"{fila['producto']}: {fila['categoria']}, {fila['precio']} €."
    return f"No encuentro el producto {producto}."


@function_tool
def leer_politica_calzado() -> str:
    """Lee las recomendaciones y el cuidado del calzado."""
    return Path("datos/politicas/calzado.md").read_text(encoding="utf-8")


pedidos = Agent(
    name="Pedidos",
    handoff_description="Envíos, seguimiento, dirección, anulación y cobros de pedidos.",
    instructions=(
        "Atiendes pedidos, envíos y cobros. Consulta pedidos.csv cuando haya un "
        "identificador y la política de envíos cuando corresponda. Para cargos "
        "bancarios no verificables, no asegures que el pago se haya hecho ni "
        "prometas un reembolso: explica qué dato falta y deriva a una persona."
    ),
    model=MODELO,
    tools=[consultar_pedido, leer_politica_envios],
)
devoluciones = Agent(
    name="Devoluciones",
    handoff_description="Cambios, devoluciones, reembolsos y garantías de productos.",
    instructions=(
        "Atiendes cambios, devoluciones y garantías. Lee la política adecuada. "
        "para un cambio de talla consulta también el pedido y las existencias. "
        "No prometas plazos ni unidades que los datos no confirmen."
    ),
    model=MODELO,
    tools=[
        consultar_pedido,
        consultar_existencias,
        leer_politica_devoluciones,
        leer_politica_garantia,
    ],
)
recepcion = Agent(
    name="Recepcion",
    instructions=(
        "Eres la recepción de Brújula. Deriva envíos, seguimiento y cobros a "
        "Pedidos. Deriva devoluciones y garantías a Devoluciones. Para preguntas "
        "de catálogo, existencias, talla o cuidado, usa tus herramientas y responde. "
        "No inventes descuentos, stock ni condiciones."
    ),
    model=MODELO,
    handoffs=[pedidos, devoluciones],
    tools=[consultar_producto, consultar_existencias, leer_politica_calzado],
)


atencion = Agent(
    name="Atencion",
    instructions=(
        "Atiendes toda la bandeja de Brújula sin delegar. Para pedidos, cobros y "
        "envíos usa sus herramientas. Para devoluciones y garantías, consulta la "
        "política adecuada. Para catálogo y existencias, usa sus herramientas. "
        "No inventes datos. Si una operación bancaria no se puede comprobar, "
        "dilo y deriva a una persona. En la primera línea escribe solo uno de estos "
        "rótulos: AREA: Pedidos, AREA: Devoluciones o AREA: Tienda. Contesta debajo."
    ),
    model=MODELO,
    tools=[
        consultar_pedido,
        leer_politica_envios,
        leer_politica_devoluciones,
        leer_politica_garantia,
        consultar_existencias,
        consultar_producto,
        leer_politica_calzado,
    ],
)
