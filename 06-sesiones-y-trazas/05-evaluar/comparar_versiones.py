"""Doce casos, dos versiones y tres repeticiones: 72 ejecuciones.

La versión A son las instrucciones de ahora. La B es la A con la frase nueva, y
nada más: si cambias dos cosas no sabrás cuál ha tenido efecto. No hay sesión, así
que cada ejecución empieza de cero, y las trazas se apagan para no llenar el panel.

Al terminar imprime los aciertos por caso, el total y las palabras de media de
cada versión, y las respuestas que el código ha rechazado. Guarda todo en
`resultados.json`, que es lo que leen `revisar_con_modelo.py` y `coste.py` sin
volver a gastar.

Es el ejemplo que más gasta del repositorio: 72 ejecuciones con dos llamadas al
modelo cada una. Tarda unos minutos.

    uv run python 06-sesiones-y-trazas/05-evaluar/comparar_versiones.py
"""

import asyncio
import json
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.items import ToolCallItem

from ajustes import elegir_modelo
from casos import (
    CASOS,
    FRASE_NUEVA,
    INSTRUCCIONES_BASE,
    consultar_pedido,
    consultar_politica,
    cumple,
)

RESULTADOS = Path("resultados.json")


def crear_agentes(modelo=None) -> dict[str, Agent]:
    """Las dos versiones, con las mismas herramientas y el mismo modelo."""
    modelo_real = modelo or elegir_modelo() or "gpt-6-luna"
    return {
        version: Agent(
            name="Atencion",
            instructions=instrucciones,
            model=modelo_real,
            tools=[consultar_pedido, consultar_politica],
        )
        for version, instrucciones in (
            ("A", INSTRUCCIONES_BASE),
            ("B", INSTRUCCIONES_BASE + FRASE_NUEVA),
        )
    }


def superadas(resultados: list[dict], caso: str, version: str) -> int:
    """Cuántas de las tres repeticiones supera esa versión en ese caso."""
    return sum(
        r["correcta"]
        for r in resultados
        if r["caso"] == caso and r["version"] == version
    )


async def main() -> None:
    agentes = crear_agentes()
    sin_trazas = RunConfig(tracing_disabled=True)
    resultados = []

    for version, agente in agentes.items():
        for caso in CASOS:
            for repeticion in (1, 2, 3):
                ejecucion = await Runner.run(
                    agente, caso.pregunta, run_config=sin_trazas
                )
                usadas = [
                    paso.tool_name
                    for paso in ejecucion.new_items
                    if isinstance(paso, ToolCallItem)
                ]
                respuesta = ejecucion.final_output
                uso = ejecucion.context_wrapper.usage
                resultados.append(
                    {
                        "caso": caso.id,
                        "version": version,
                        "repeticion": repeticion,
                        "respuesta": respuesta,
                        "correcta": cumple(caso, respuesta, usadas),
                        "entrada": uso.input_tokens,
                        "salida": uso.output_tokens,
                    }
                )

    print("Respuestas:", len(resultados))
    print()
    print("Caso  A    B    Para B")
    for caso in CASOS:
        a, b = superadas(resultados, caso.id, "A"), superadas(resultados, caso.id, "B")
        quien_gana = "gana" if b > a else "pierde" if b < a else "igual"
        print(f"{caso.id}    {a}/3  {b}/3  {quien_gana}")

    for version in agentes:
        suyas = [r for r in resultados if r["version"] == version]
        total = sum(r["correcta"] for r in suyas)
        palabras = sum(len(r["respuesta"].split()) for r in suyas) / len(suyas)
        print(f"Versión {version}: {total} de 36, {palabras:.0f} palabras de media")

    fallidas = [r for r in resultados if not r["correcta"]]
    print()
    if not fallidas:
        print("El código no ha rechazado ninguna respuesta.")
    for r in fallidas:
        print(r["version"], r["caso"], r["respuesta"])

    RESULTADOS.write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print()
    print(f"Guardado en {RESULTADOS}, para el revisor y para el coste.")


if __name__ == "__main__":
    asyncio.run(main())