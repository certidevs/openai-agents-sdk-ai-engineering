"""Prepara las importaciones de todas las pruebas del repositorio.

Dos cosas:

- Las carpetas de módulo empiezan por un número, así que no se pueden importar
  como paquete. Aquí se añade al camino de importación la carpeta `plantillas`
  de cada módulo y se importa el fichero suelto.
- Se desactivan las trazas, para que ninguna prueba intente enviar nada.

Ninguna prueba llama a la API: todas usan un modelo simulado
(`ScriptedModel`), ficheros de datos o funciones de mentira.
"""

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent

# Nada de trazas desde estas pruebas, aunque el entorno tuviera una clave.
os.environ.setdefault("OPENAI_AGENTS_DISABLE_TRACING", "1")

for ruta in sorted(RAIZ.glob("*-*/plantillas")):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))