"""Descarga los datos de Brújula y los deja en esta carpeta.

Uso, desde la carpeta del repositorio:

    uv run python datos/descargar.py

Baja asistente.zip, lo descomprime y copia su contenido junto a este fichero:
los CSV, los JSON, las políticas, los mensajes del buzón y los adjuntos. Si ya
están descargados, no vuelve a bajar nada. Los datos son inventados y los
pondiste la tienda Brújula, que tampoco existe.
"""

import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

URL = "https://files.certidevs.com/downloads/1866af1a10f4225e/asistente.zip"
AQUI = Path(__file__).resolve().parent
ZIP = AQUI / "asistente.zip"
CARPETA = Path("asistente") / "datos"
LEEME = Path("asistente") / "LEEME.txt"
FICHEROS = [
    "mensajes.csv",
    "formulario.jsonl",
    "chat_largo.json",
    "casos.json",
    "registro_2025.jsonl",
    "pedidos.csv",
    "lineas_pedido.csv",
    "productos.csv",
    "existencias.csv",
    "buzon/buzon-1.mp3",
    "buzon/buzon-2.mp3",
    "politicas/devoluciones.md",
    "politicas/envios.md",
    "politicas/garantia.md",
    "politicas/calzado.md",
]


def descargar() -> None:
    if ZIP.exists():
        print(f"Ya está descargado: {ZIP.name}")
        return
    print("Descargando asistente.zip...")
    with urllib.request.urlopen(URL) as respuesta, ZIP.open("wb") as destino:
        shutil.copyfileobj(respuesta, destino)


def descomprimir() -> None:
    with tempfile.TemporaryDirectory() as temporal:
        with zipfile.ZipFile(ZIP) as archivo:
            archivo.extractall(temporal)
        origen = Path(temporal) / CARPETA
        if not origen.is_dir():
            sys.exit(f"El zip no contiene la carpeta {CARPETA}: revisa la descarga.")
        for fichero in sorted(origen.rglob("*")):
            if not fichero.is_file():
                continue
            destino = AQUI / fichero.relative_to(origen)
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(fichero, destino)
            print(f"  {destino.relative_to(AQUI.parent)}")
        leeme = Path(temporal) / LEEME
        if leeme.exists():
            shutil.copyfile(leeme, AQUI / "LEEME.txt")


def comprobar() -> None:
    faltan = [nombre for nombre in FICHEROS if not (AQUI / nombre).exists()]
    if faltan:
        sys.exit("Faltan ficheros de datos: " + ", ".join(faltan))
    print(f"Listo: {len(FICHEROS)} ficheros comprobados en {AQUI.name}/")


if __name__ == "__main__":
    descargar()
    descomprimir()
    comprobar()