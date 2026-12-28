"""Cuánto cuesta acuerdarse: los tokens de entrada crecen con el historial.

Es una charla de diez preguntas en la que el cliente dice su número de pie al
principio. Cada turno vuelve a enviar todo lo guardado, así que la entrada va
subiendo. Al final se pregunta por ese número con `SessionSettings(limit=6)`, que
recupera solo los seis últimos elementos: la entrada baja y el número ha quedado
fuera.

Llama a la API once veces, y son las que más entrada gastan de la lección porque
las normas viajan en cada turno.

    uv run python 06-sesiones-y-trazas/01-sesiones/diez_turnos.py
"""

import asyncio

from agents import RunConfig, Runner, SQLiteSession, SessionSettings

from agente_atencion import BASE, crear_agente

PREGUNTAS = [
    "Calzo un 43 y quiero cambiar de talla las botas del pedido 56128.",
    "¿Las puedo probar en casa?",
    "¿Cuánto tarda un envío a Baleares?",
    "¿Y a Canarias?",
    "¿Cuánto cuesta el envío urgente?",
    "¿Se puede devolver una crema solar abierta?",
    "¿En cuántos días me devolvéis el dinero?",
    "¿Puedo devolver en una tienda física?",
    "¿Qué hago si el paquete llega golpeado?",
    "¿Hasta cuándo puedo devolver una compra de diciembre?",
]


async def main() -> None:
    agente = crear_agente()
    larga = SQLiteSession("chat-web-102", BASE)
    await larga.clear_session()
    for turno, pregunta in enumerate(PREGUNTAS, start=1):
        resultado = await Runner.run(agente, pregunta, session=larga)
        entrada = resultado.context_wrapper.usage.input_tokens
        print(f"Turno {turno}: {entrada} tokens de entrada")

    limitada = await Runner.run(
        agente,
        "¿Qué número calzo?",
        session=larga,
        run_config=RunConfig(session_settings=SessionSettings(limit=6)),
    )
    print("Con limit=6:", limitada.context_wrapper.usage.input_tokens, "tokens")
    print("Respuesta:", limitada.final_output)
    print()
    print("El límite cuenta elementos y no turnos: puede partir un turno a la mitad.")


if __name__ == "__main__":
    asyncio.run(main())