import asyncio
import textwrap

from sistema import atender

CASOS = [
    ("1001", "Alba López", "¿Cómo va mi pedido 56266?"),
    ("1002", "Sofía García", "Quiero devolver el pedido 56226: me queda pequeño."),
]


async def main():
    for cliente_id, nombre, mensaje in CASOS:
        destino, texto = await atender(cliente_id, mensaje)
        print(f"{nombre}: {destino}")
        print(textwrap.indent(textwrap.fill(texto, 76), "    "))


asyncio.run(main())
