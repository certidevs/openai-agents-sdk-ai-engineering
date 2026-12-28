"""Reproducir el fallo: la respuesta suena segura y el fichero dice otra cosa.

Con el desfase puesto, la herramienta entrega los datos del pedido siguiente con
el número del que preguntan, y el modelo los copia. El programa no da ningún
error. Repítelo las veces que haga falta con la misma pregunta: así se define
reproducir un fallo.

Llama a la API dos veces (una pide la herramienta y otra contesta).

    uv run python 06-sesiones-y-trazas/04-depurar/reproducir_fallo.py
"""

import asyncio

from agents import Runner

import consultas
from consultas import PEDIDO, PREGUNTA, crear_agente


async def main() -> None:
    agente = crear_agente()
    resultado = await Runner.run(agente, PREGUNTA)
    uso = resultado.context_wrapper.usage
    print("Respuesta:", resultado.final_output)
    print("Peticiones:", uso.requests, "| tokens:", uso.total_tokens)
    print()
    print(f"El desfase puesto vale {consultas.DESFASE}. Mira de dónde sale ese dato")
    print(f"con leer_traza.py, y arréglalo cambiando solo el desfase a 0.")
    print(f"El pedido por el que preguntan es el {PEDIDO}.")


if __name__ == "__main__":
    asyncio.run(main())