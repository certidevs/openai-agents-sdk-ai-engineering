"""Cuánto cuesta repetir la evaluación, sin llamar a nadie.

Cada vez que toques las instrucciones vas a repetir la evaluación, así que
conviene saber su precio. Lee `resultados.json` y, si está, `revision.json`, y
calcula el gasto con las tarifas por millón de tokens de las fichas de los dos
modelos, sin contar descuentos por caché.

    uv run python 06-sesiones-y-trazas/05-evaluar/coste.py
"""

import json
import sys
from pathlib import Path

RESULTADOS = Path("resultados.json")
REVISION = Path("revision.json")
# Tarifas por millón de tokens del agente y del revisor de la lección.
AGENTE = (0.10, 0.50)
REVISOR = (2.00, 10.00)


def coste(entrada: int, salida: int, tarifas: tuple[float, float]) -> float:
    """Dólares de una lista de tokens de entrada y de salida."""
    precio_entrada, precio_salida = tarifas
    return (entrada * precio_entrada + salida * precio_salida) / 1e6


def main() -> None:
    if not RESULTADOS.exists():
        sys.exit(
            f"Falta {RESULTADOS}: ejecuta antes comparar_versiones.py y, si quieres "
            "contar también el revisor, revisar_con_modelo.py."
        )
    resultados = json.loads(RESULTADOS.read_text(encoding="utf-8"))
    total = 0.0
    for version in ("A", "B"):
        suyas = [r for r in resultados if r["version"] == version]
        entrada = sum(r["entrada"] for r in suyas)
        salida = sum(r["salida"] for r in suyas)
        gasto = coste(entrada, salida, AGENTE)
        total += gasto
        print(
            f"Versión {version}: {salida} tokens de salida, "
            f"{entrada} de entrada, {gasto:.4f} $"
        )

    if not REVISION.exists():
        print("Revisor: sin datos, ejecuta revisar_con_modelo.py")
    else:
        revision = json.loads(REVISION.read_text(encoding="utf-8"))
        gasto = coste(revision["entrada"], revision["salida"], REVISOR)
        total += gasto
        print(f"Revisor: {revision['salida']} tokens de salida, {gasto:.4f} $")

    print(f"Total: {total:.4f} $")
    print()
    print("La B no sale más barata aunque conteste con menos palabras: en los tokens")
    print("de salida entra también el razonamiento del modelo, que no ves.")


if __name__ == "__main__":
    main()