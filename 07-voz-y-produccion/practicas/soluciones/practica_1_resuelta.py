"""Solución de la práctica 1 del módulo 7: el gasto por día y su tope.

    uv run python 07-voz-y-produccion/practicas/soluciones/practica_1_resuelta.py
"""

import json
import tempfile
from pathlib import Path

# Dólares por millón de tokens: entrada, leídos de la caché, escritos y salida.
PRECIOS = {
    "gpt-6-luna": (0.10, 0.01, 0.125, 0.50),
    "gpt-6.2-sol": (2.00, 0.10, 2.50, 10.00),
}

FICHAS_DE_PRUEBA = [
    {"dia": "2026-01-02", "modelo": "gpt-6-luna", "entrada": 9000, "salida": 400},
    {"dia": "2026-01-02", "modelo": "gpt-6-luna", "entrada": 1200, "salida": 60},
    {"dia": "2026-01-03", "modelo": "gpt-6.2-sol", "entrada": 4000, "salida": 300},
    {"dia": "2026-01-03", "modelo": "gpt-6-luna", "entrada": 800, "salida": 50},
]
TOPE = 0.001  # dólares por día


def coste(modelo: str, uso: dict) -> float:
    """Los dólares de una ejecución, según su modelo y sus tokens."""
    entrada, leido, escrito, salida = PRECIOS[modelo]
    normales = uso["entrada"] - uso["leidos"] - uso["escritos"]
    total = normales * entrada + uso["leidos"] * leido
    total += uso["escritos"] * escrito + uso["salida"] * salida
    return round(total / 1e6, 6)


def fichas(ruta: Path) -> list[dict]:
    """Las fichas de un fichero JSONL, sin las líneas vacías."""
    leidas = []
    with Path(ruta).open(encoding="utf-8") as archivo:
        for linea in archivo:
            if linea.strip():
                leidas.append(json.loads(linea))
    return leidas


def resumen(fichas_ejecutadas: list[dict]) -> dict:
    """De día a cuántas ejecuciones se hicieron y cuántos dólares suman."""
    por_dia: dict[str, list] = {}
    for ficha in fichas_ejecutadas:
        ejecuciones, dolares = por_dia.setdefault(ficha["dia"], [0, 0.0])
        por_dia[ficha["dia"]] = [ejecuciones + 1, dolares + ficha["dolares"]]
    return {dia: (veces, round(dolares, 6)) for dia, (veces, dolares) in por_dia.items()}


def avisos(resumen_diario: dict, tope: float) -> list[str]:
    """Los días que pasan del tope, del que más gastó al que menos."""
    lineas = []
    for dia, (veces, dolares) in sorted(resumen_diario.items(), key=lambda par: -par[1][1]):
        if dolares > tope:
            texto = f"{dolares:.6f}".replace(".", ",")
            lineas.append(f"{dia}: {texto} $ en {veces} ejecuciones")
    return lineas


if __name__ == "__main__":
    assert coste("gpt-6-luna", {"entrada": 9000, "leidos": 0, "escritos": 0, "salida": 400}) == 0.0011
    assert coste("gpt-6-luna", {"entrada": 1200, "leidos": 1200, "escritos": 0, "salida": 0}) == 0.000012
    assert coste("gpt-6-luna", {"entrada": 1000, "leidos": 0, "escritos": 1000, "salida": 0}) == 0.000125

    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "uso.jsonl"
        with ruta.open("w", encoding="utf-8") as archivo:
            for ficha in FICHAS_DE_PRUEBA:
                ficha = dict(ficha)
                ficha["dolares"] = coste(ficha["modelo"], {**ficha, "leidos": 0, "escritos": 0})
                archivo.write(json.dumps(ficha, ensure_ascii=False) + "\n")
            archivo.write("\n")

        leidas = fichas(ruta)
        assert len(leidas) == 4, "una ficha por línea y las líneas vacías fuera"
        assert leidas[0]["dia"] == "2026-01-02"

        por_dia = resumen(leidas)
        assert set(por_dia) == {"2026-01-02", "2026-01-03"}
        assert por_dia["2026-01-02"][0] == 2
        assert por_dia["2026-01-03"][0] == 2

        assert avisos(por_dia, TOPE) == [
            "2026-01-03: 0,011105 $ en 2 ejecuciones",
            "2026-01-02: 0,001250 $ en 2 ejecuciones",
        ]
        assert avisos(por_dia, 1.0) == []

    print("Práctica 1 superada: el gasto por día sale del propio registro")
