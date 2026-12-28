import asyncio
import json
import textwrap
from pathlib import Path

from agents import Runner

from sistema import CONFIG, atencion, recepcion

CASOS_A_REVISAR = ("cambio-talla", "reembolso-anulado", "cambio-direccion")
REPETICIONES = 3


def nombres_herramientas(resultado) -> list[str]:
    nombres = []
    for elemento in resultado.new_items:
        tipo = type(elemento).__name__
        if tipo == "ToolCallItem":
            nombres.append(elemento.tool_name)
        elif tipo == "HandoffCallItem":
            nombres.append(elemento.raw_item.name)
    return nombres


async def ejecutar(caso, agente):
    resultado = await Runner.run(agente, caso["mensaje"], run_config=CONFIG)
    return resultado, nombres_herramientas(resultado)


async def principal() -> None:
    casos = json.loads(Path("datos/casos.json").read_text(encoding="utf-8"))
    elegidos = [caso for caso in casos if caso["caso"] in CASOS_A_REVISAR]
    for caso in elegidos:
        vueltas = []
        for _ in range(REPETICIONES):
            vueltas.append(
                await asyncio.gather(ejecutar(caso, recepcion), ejecutar(caso, atencion))
            )
        esperadas = set(caso["herramientas"])
        completas_tres = sum(
            esperadas.issubset(set(vuelta[0][1])) for vuelta in vueltas
        )
        completas_uno = sum(
            esperadas.issubset(set(vuelta[1][1])) for vuelta in vueltas
        )
        sistema, herramientas_sistema = vueltas[-1][0]
        unico, herramientas_unico = vueltas[-1][1]
        print(
            f"Caso {caso['caso']}: fuentes requeridas = "
            f"{', '.join(sorted(esperadas))}"
        )
        print(
            f"Tres agentes: herramientas completas {completas_tres}/3, "
            f"última vuelta: {', '.join(herramientas_sistema) or 'ninguna'}"
        )
        print(
            f"Agente único: herramientas completas {completas_uno}/3, "
            f"última vuelta: {', '.join(herramientas_unico) or 'ninguna'}"
        )
        respuesta_sistema = textwrap.shorten(str(sistema.final_output), width=96)
        respuesta_unico = textwrap.shorten(str(unico.final_output), width=96)
        print("Respuesta del especialista:", respuesta_sistema)
        print()
        print("Respuesta del agente único:", respuesta_unico)


asyncio.run(principal())
