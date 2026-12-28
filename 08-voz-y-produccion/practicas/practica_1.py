"""Práctica 1: cuánto costó cada día y cuándo pasó del tope.

Mirar el coste de una ejecución sirve poco: lo que hay que vigilar es la suma de
todas. `uso.jsonl` tiene una línea por ejecución, y esta práctica las lee, hace las
cuentas y avisa de los días que se pasan de un tope.

Te faltan cuatro piezas:

1. `coste(modelo, uso)`: los dólares de una ejecución. `uso` es un diccionario con
   las claves `entrada`, `leidos`, `escritos` y `salida`, en tokens; los precios
   están en `PRECIOS`, por millón de tokens, en ese mismo orden. Redondea a seis
   decimales, como las fichas del repositorio.
2. `fichas(ruta)`: la lista de fichas de un fichero JSONL, saltando las líneas
   vacías. Cada ficha es un diccionario con al menos `dia`, `modelo` y `dolares`.
3. `resumen(fichas)`: un diccionario que va de día a una tupla con cuántas
   ejecuciones se hicieron y cuántos dólares suman, redondeado a seis decimales.
4. `avisos(resumen, tope)`: los días que pasan de `tope`, con el texto
   "2026-01-02: 0,431 $ en 12 ejecuciones", de mayor gasto a menor, con la coma
   como separador decimal.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 08-voz-y-produccion/practicas/practica_1.py

No llama a la API: las fichas están escritas a mano en la propia comprobación. La
solución está en `soluciones/practica_1_resuelta.py`.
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
    raise NotImplementedError("Falta escribir coste().")


def fichas(ruta: Path) -> list[dict]:
    """Las fichas de un fichero JSONL, sin las líneas vacías."""
    raise NotImplementedError("Falta escribir fichas().")


def resumen(fichas_ejecutadas: list[dict]) -> dict:
    """De día a cuántas ejecuciones se hicieron y cuántos dólares suman."""
    raise NotImplementedError("Falta escribir resumen().")


def avisos(resumen_diario: dict, tope: float) -> list[str]:
    """Los días que pasan del tope, del que más gastó al que menos."""
    raise NotImplementedError("Falta escribir avisos().")


if __name__ == "__main__":
    # Una ejecución de 9000 de entrada y 400 de salida: 900 + 200 = 0,0011 $.
    assert coste("gpt-6-luna", {"entrada": 9000, "leidos": 0, "escritos": 0, "salida": 400}) == 0.0011
    # Con la caché, la entrada sale más barata: 1200 tokens leídos a 0,01.
    assert coste("gpt-6-luna", {"entrada": 1200, "leidos": 1200, "escritos": 0, "salida": 0}) == 0.000012
    # Lo escrito en la caché se paga un cuarto más que mandarlo sin caché.
    assert coste("gpt-6-luna", {"entrada": 1000, "leidos": 0, "escritos": 1000, "salida": 0}) == 0.000125

    with tempfile.TemporaryDirectory() as carpeta:
        ruta = Path(carpeta) / "uso.jsonl"
        ruta.write_text(
            "\n".join(json.dumps(f, ensure_ascii=False) for f in FICHAS_DE_PRUEBA) + "\n\n",
            encoding="utf-8",
        )
        leidas = fichas(ruta)
        assert len(leidas) == 4, "una ficha por línea y las líneas vacías fuera"
        assert leidas[0]["dia"] == "2026-01-02"

        por_dia = resumen(leidas)
        assert set(por_dia) == {"2026-01-02", "2026-01-03"}
        assert por_dia["2026-01-02"][0] == 2
        assert por_dia["2026-01-03"][0] == 2

        # El día caro es el del modelo grande: 0,011105 $ contra 0,001250 $.
        assert avisos(por_dia, TOPE) == [
            "2026-01-03: 0,011105 $ en 2 ejecuciones",
            "2026-01-02: 0,001250 $ en 2 ejecuciones",
        ]
        assert avisos(por_dia, 1.0) == []

    print("Práctica 1 superada: el gasto por día sale del propio registro")
