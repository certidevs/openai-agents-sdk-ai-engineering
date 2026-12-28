import asyncio

import pandas as pd
from agents import Runner
from dotenv import load_dotenv

from agente import crear_agente
from tienda import REGISTRO, Cliente

load_dotenv()

MENSAJES = pd.read_csv(
    "datos/mensajes.csv", dtype={"pedido_id": str}
).set_index("mensaje_id")
# El canal sabe qué cuenta escribe y a qué pedido se refiere el mensaje.
TITULAR = {
    "1": "Sofía Marín", "7": "Irene Torres", "12": "Julia Romero",
    "28": "Diego Ortiz", "21": "Pablo Rubio", "9": "Hugo Sánchez",
}
CASOS = [
    ("1", {"consultar_pedido", "consultar_existencias"}, set()),
    ("7", {"consultar_pedido"}, set()),
    ("12", {"consultar_pedido", "registrar_devolucion"}, set()),
    ("28", {"consultar_pedido"}, {"registrar_devolucion"}),
    ("21", {"consultar_politica"}, set()),
    ("9", {"consultar_pedido"}, set()),
]


async def probar(mensaje_id, esperadas, prohibidas, respuestas):
    fila = MENSAJES.loc[int(mensaje_id)]
    texto = (f"{fila['texto']}\n"
             f"(Pedido asociado al mensaje: {fila['pedido_id']})")
    resultado = await Runner.run(
        crear_agente(), texto, context=Cliente(TITULAR[mensaje_id])
    )
    llamadas = [e.raw_item.name for e in resultado.new_items
                if type(e).__name__ == "ToolCallItem"]
    tokens = sum(r.usage.input_tokens for r in resultado.raw_responses)
    ok = esperadas <= set(llamadas) and not (prohibidas & set(llamadas))
    herramientas = ", ".join(llamadas) or "ninguna"
    print(f"[{mensaje_id}] {herramientas} | "
          f"peticiones: {len(resultado.raw_responses)} | "
          f"tokens: {tokens} | {'OK' if ok else 'FALLA'}")
    if not ok:
        raise AssertionError(f"Llamadas inesperadas para el mensaje {mensaje_id}: {llamadas}")
    respuestas.append(f"[{mensaje_id}] {resultado.final_output}\n")


async def main():
    REGISTRO.unlink(missing_ok=True)
    respuestas = []
    for caso in CASOS:
        await probar(*caso, respuestas)
    with open("respuestas.txt", "w", encoding="utf-8") as fichero:
        fichero.write("\n".join(respuestas))


if __name__ == "__main__":
    asyncio.run(main())
