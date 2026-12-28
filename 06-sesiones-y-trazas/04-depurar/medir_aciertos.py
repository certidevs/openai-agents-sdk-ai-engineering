"""Medir si retocar las instrucciones arregla el fallo (no lo arregla).

`acertar` repite la pregunta varias veces y cuenta las respuestas que dicen que el
pedido está devuelto. Primero con las instrucciones de ahora, después con
"No te equivoques" añadido, y al final con la herramienta arreglada, cambiando
solo `DESFASE` a 0.

El modelo copia lo que le da la herramienta, así que la frase no cambia nada y lo
que cambia el fallo es el código.

Llama a la API quince veces: cinco con cada versión y cinco con la arreglada.

    uv run python 06-sesiones-y-trazas/04-depurar/medir_aciertos.py
"""

import asyncio

from agents import Runner

import consultas
from consultas import PREGUNTA, crear_agente


async def acertar(agente_a_probar, veces: int = 5) -> int:
    """Cuántas de `veces` respuestas dicen que el pedido está devuelto."""
    aciertos = 0
    for _ in range(veces):
        resultado = await Runner.run(agente_a_probar, PREGUNTA)
        aciertos += "devuelto" in resultado.final_output.lower()
    print(f"Dice que está devuelto: {aciertos} de {veces}")
    return aciertos


async def main() -> None:
    agente = crear_agente()
    print(f"Con el desfase a {consultas.DESFASE}, instrucciones de ahora:")
    await acertar(agente)

    terco = agente.clone(
        instructions=consultas.INSTRUCCIONES + " No te equivoques."
    )
    print("Pidiendo que no se equivoque:")
    await acertar(terco)

    consultas.DESFASE = 0
    print(f"Con el desfase a {consultas.DESFASE} y las mismas instrucciones:")
    await acertar(agente)
    print()
    print("Cinco aciertos no prueban que todos los pedidos salgan bien, pero sí")
    print("que este ya no mira el de al lado.")


if __name__ == "__main__":
    asyncio.run(main())