"""Un segundo modelo revisa las respuestas y se compara con el código.

Lee el `resultados.json` que escribió `comparar_versiones.py` y, caso por caso,
manda al revisor la pregunta, las respuestas de las dos versiones y las fuentes
del agente: los pedidos que se nombran y las normas. Con `output_type` la
respuesta llega como un objeto `Revision`, y un `assert` comprueba que no se ha
saltado ninguna.

Después imprime el recuento del revisor junto al del código, y hasta cinco
rechazos con su motivo, de casos o versiones distintos, para leerlos con la norma
al lado: el revisor también se equivoca.

Llama a la API doce veces al modelo del revisor, que es el más caro de la lección.

    uv run python 06-sesiones-y-trazas/05-evaluar/revisar_con_modelo.py
"""

import asyncio
import json
import sys
from pathlib import Path

from agents import RunConfig, Runner

from casos import CASOS, leer_pedidos
from revisor import NORMAS, crear_revisor

RESULTADOS = Path("resultados.json")
REVISION = Path("revision.json")


def leer_resultados() -> list[dict]:
    if not RESULTADOS.exists():
        sys.exit(
            f"Falta {RESULTADOS}. Ejecuta antes 06-sesiones-y-trazas/05-evaluar/"
            "comparar_versiones.py, que es quien escribe las respuestas."
        )
    return json.loads(RESULTADOS.read_text(encoding="utf-8"))


async def main() -> None:
    resultados = leer_resultados()
    sin_trazas = RunConfig(tracing_disabled=True)
    revisor = crear_revisor()
    juicios: dict[tuple[str, str, int], dict] = {}
    usos = []

    for caso in CASOS:
        lote = {
            "pregunta": caso.pregunta,
            "normas": NORMAS,
            "pedidos": [p for p in leer_pedidos() if p["pedido_id"] in caso.pregunta],
            "respuestas": [
                {c: r[c] for c in ("version", "repeticion", "respuesta")}
                for r in resultados
                if r["caso"] == caso.id
            ],
        }
        revision = await Runner.run(
            revisor, json.dumps(lote, ensure_ascii=False), run_config=sin_trazas
        )
        usos.append(revision.context_wrapper.usage)
        for veredicto in revision.final_output.veredictos:
            juicios[(caso.id, veredicto.version, veredicto.repeticion)] = {
                "adecuada": veredicto.adecuada,
                "motivo": veredicto.motivo,
            }

    assert len(juicios) == len(resultados), (len(juicios), len(resultados))

    print("Caso  Revisor A/B   Para B")
    for caso in CASOS:
        r_a, r_b = (
            sum(juicios[(caso.id, version, n)]["adecuada"] for n in (1, 2, 3))
            for version in ("A", "B")
        )
        quien_gana = "gana" if r_b > r_a else "pierde" if r_b < r_a else "igual"
        print(f"{caso.id}         {r_a}/{r_b}          {quien_gana}")

    for version in ("A", "B"):
        total = sum(
            v["adecuada"] for (_, x, _), v in juicios.items() if x == version
        )
        print(f"Versión {version} según el revisor: {total} de 36")

    print()
    muestra = muestreo(resultados, juicios)
    if not muestra:
        print("El revisor no ha rechazado ninguna respuesta.")
    for numero, version, repeticion, motivo in muestra:
        respuesta = next(
            r["respuesta"]
            for r in resultados
            if (r["caso"], r["version"], r["repeticion"])
            == (numero, version, repeticion)
        )
        print(f"Caso {numero}, versión {version}")
        print("  Respuesta:", respuesta)
        print("  Motivo:   ", motivo)

    REVISION.write_text(
        json.dumps(
            {
                "juicios": {
                    "|".join(map(str, clave)): valor for clave, valor in juicios.items()
                },
                "entrada": sum(u.input_tokens for u in usos),
                "salida": sum(u.output_tokens for u in usos),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print()
    print(f"Guardado en {REVISION}, para calcular el coste.")


def muestreo(resultados: list[dict], juicios: dict, maximo: int = 5) -> list[tuple]:
    """Hasta `maximo` rechazos, de casos o versiones distintos."""
    vistos: set[tuple[str, str]] = set()
    muestra = []
    for (numero, version, repeticion), juicio in sorted(juicios.items()):
        if not juicio["adecuada"] and (numero, version) not in vistos:
            vistos.add((numero, version))
            muestra.append((numero, version, repeticion, juicio["motivo"]))
    return muestra[:maximo]


if __name__ == "__main__":
    asyncio.run(main())