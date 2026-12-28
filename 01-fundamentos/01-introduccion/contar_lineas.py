from pathlib import Path

# En este repositorio los dos ficheros están junto a este script.
AQUI = Path(__file__).resolve().parent

for nombre in ("api_manual.py", "agente_sdk.py"):
    lineas = (AQUI / nombre).read_text(encoding="utf-8").splitlines()
    print(f"{nombre}: {len(lineas)} líneas")