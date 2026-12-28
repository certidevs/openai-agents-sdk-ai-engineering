"""Qué hay dentro del fichero de una conversación, leído con sqlite3.

Cada fila de la tabla agent_messages es un elemento de la conversación escrito en
JSON: mensajes del cliente y del agente, el razonamiento del modelo cuando lo
hay, y la petición y el resultado de cada herramienta. Por eso un turno puede
ocupar más de una fila.

No llama a la API, pero necesita el fichero que escribe con_y_sin_sesion.py.

    uv run python 06-sesiones-y-trazas/01-sesiones/leer_elementos.py
"""

import json
import sqlite3
import sys
from pathlib import Path

from agente_atencion import BASE

if not Path(BASE).exists():
    sys.exit(
        f"Falta {BASE}. Ejecuta antes 06-sesiones-y-trazas/01-sesiones/"
        "con_y_sin_sesion.py, que es quien escribe la conversación."
    )

with sqlite3.connect(BASE) as base:
    consulta = "SELECT message_data FROM agent_messages ORDER BY id"
    filas = base.execute(consulta).fetchall()

for numero, (dato,) in enumerate(filas, start=1):
    elemento = json.loads(dato)
    contenido = elemento.get("content") or ""
    if isinstance(contenido, list):
        contenido = " ".join(parte.get("text", "") for parte in contenido)
    print(numero, elemento.get("role") or elemento["type"], contenido[:70])

print()
print("En tu programa, lee el historial con await sesion.get_items(): el nombre")
print("de las tablas es un detalle interno del fichero.")