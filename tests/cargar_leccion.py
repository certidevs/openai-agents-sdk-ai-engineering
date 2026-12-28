"""Carga un fichero de una lección con un nombre único de módulo.

Varias carpetas de lección tienen un `tienda.py` o un `ajustes.py`: sin
un nombre propio, Python reutilizaría el primero que haya importado. Con
`importlib` se carga el fichero indicado y, si el fichero importa a su
vecino con `from tienda import ...`, se deja su carpeta en `sys.path`
solo durante la carga y se restaura lo que había en `sys.modules`.
"""

import importlib.util
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def cargar(nombre_unico: str, ruta: str, con_vecinos: bool = False):
    fichero = RAIZ / ruta
    spec = importlib.util.spec_from_file_location(nombre_unico, fichero)
    modulo = importlib.util.module_from_spec(spec)
    guardados = {}
    if con_vecinos:
        guardados["tienda"] = sys.modules.get("tienda")
        guardados["ajustes"] = sys.modules.get("ajustes")
        sys.path.insert(0, str(fichero.parent))
        try:
            spec.loader.exec_module(modulo)
        finally:
            if guardados["tienda"] is None:
                sys.modules.pop("tienda", None)
            else:
                sys.modules["tienda"] = guardados["tienda"]
            if guardados["ajustes"] is None:
                sys.modules.pop("ajustes", None)
            else:
                sys.modules["ajustes"] = guardados["ajustes"]
            sys.path.remove(str(fichero.parent))
    else:
        spec.loader.exec_module(modulo)
    return modulo
