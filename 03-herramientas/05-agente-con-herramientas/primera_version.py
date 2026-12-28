import asyncio

import pandas as pd
from agents import Agent, Runner
from agents.decorators import tool
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
EXISTENCIAS = pd.read_csv("datos/existencias.csv", dtype={"talla": str})
PRODUCTOS = pd.read_csv("datos/productos.csv", dtype={"producto_id": str})


@tool
def consultar_existencias(producto_id: str, talla: str) -> str:
    """Devuelve las unidades que quedan de un producto en una talla.

    Args:
        producto_id: Identificador del producto en la tienda.
        talla: Talla, por ejemplo 42 o M.
    """
    producto = PRODUCTOS[PRODUCTOS["producto_id"] == producto_id]
    if producto.empty:
        return f"No existe el producto {producto_id}."
    nombre = producto.iloc[0]["producto"]
    fila = EXISTENCIAS[
        (EXISTENCIAS["producto"] == nombre) & (EXISTENCIAS["talla"] == talla)
    ]
    if fila.empty:
        return f"No hay registro de {nombre} en la talla {talla}."
    return f"{nombre}, talla {talla}: {int(fila.iloc[0]['unidades'])} unidades."


async def main():
    agente = Agent(
        name="Devoluciones",
        model=elegir_modelo() or "gpt-6-luna",
        tools=[consultar_existencias],
        instructions="Responde en español, en texto plano y en menos de 60 palabras.",
    )
    resultado = await Runner.run(
        agente, "Quiero las zapatillas Ordesa en talla 42. ¿Hay?"
    )
    for item in resultado.new_items:
        if type(item).__name__ == "ToolCallItem":
            print("Llamada:", item.raw_item.name, item.raw_item.arguments)
    print("Respuesta:", resultado.final_output)


if __name__ == "__main__":
    asyncio.run(main())
