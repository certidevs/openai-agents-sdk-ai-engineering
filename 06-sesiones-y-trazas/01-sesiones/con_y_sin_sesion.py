"""La misma pregunta de seguimiento, sin sesión y con la conversación guardada.

Sin sesión, el modelo solo recibe "¿Y cuánto me cuesta?" y no puede saber de qué
hablas. Con una `SQLiteSession`, la primera frase se guarda y vuelve a entrar en
la segunda ejecución, así que la respuesta aplica la norma del cambio de talla.

Llama a la API dos veces y deja la conversación en conversaciones.db, que es el
fichero que lee `leer_elementos.py`.

    uv run python 06-sesiones-y-trazas/01-sesiones/con_y_sin_sesion.py
"""

import asyncio

from agents import Runner, SQLiteSession

from agente_atencion import BASE, PRIMERO, SEGUIMIENTO, crear_agente


async def main() -> None:
    agente = crear_agente()
    sin_sesion = await Runner.run(agente, SEGUIMIENTO)

    # El primer argumento identifica la conversación y el segundo el fichero.
    sesion = SQLiteSession("chat-web-101", BASE)
    # Así se puede volver a ejecutar el ejemplo y la charla empieza en limpio.
    await sesion.clear_session()
    await Runner.run(agente, PRIMERO, session=sesion)
    con_sesion = await Runner.run(agente, SEGUIMIENTO, session=sesion)

    print("Sin sesión:", sin_sesion.final_output)
    print("Con sesión:", con_sesion.final_output)


if __name__ == "__main__":
    asyncio.run(main())