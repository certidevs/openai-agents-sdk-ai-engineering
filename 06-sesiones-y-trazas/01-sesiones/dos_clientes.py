"""Dos clientes distintos que usan el mismo identificador de conversación.

Ana cuenta su caso y Luis, que no ha dicho nada, pregunta qué número de pedido ha
dado. Son dos objetos `SQLiteSession` distintos en Python y da igual: el
identificador y el fichero deciden qué historial se lee, así que Luis recibe el
pedido de Ana.

Llama a la API dos veces.

    uv run python 06-sesiones-y-trazas/01-sesiones/dos_clientes.py
"""

import asyncio

from agents import Runner, SQLiteSession

from agente_atencion import crear_agente

PREGUNTA_ANA = "Quiero devolver las botas del pedido 56128."
PREGUNTA_LUIS = "¿Qué número de pedido te acabo de dar?"


async def main() -> None:
    agente = crear_agente()
    # El mismo identificador en los dos: es el fallo que se quiere ver.
    ana = SQLiteSession("chat-web", "compartida.db")
    luis = SQLiteSession("chat-web", "compartida.db")
    await ana.clear_session()

    await Runner.run(agente, PREGUNTA_ANA, session=ana)
    respuesta = await Runner.run(agente, PREGUNTA_LUIS, session=luis)
    print("Luis recibe:", respuesta.final_output)
    print()
    print("Genera un identificador por conversación en el servidor, por ejemplo")
    print("con uuid4(), y compruébalo en cada mensaje: no aceptes el del navegador.")


if __name__ == "__main__":
    asyncio.run(main())