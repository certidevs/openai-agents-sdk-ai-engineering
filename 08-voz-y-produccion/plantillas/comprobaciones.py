"""El programa que ejecuta una lista de comprobación, para llevar a tu proyecto.

Lévalo a tu proyecto: antes de abrir un agente a clientes conviene un programa que
diga, con nombre y motivo, qué puntos faltan, y que salga con error si falta alguno,
para poder ponerlo en la integración continua. Esta pieza es quien recorre los
puntos y escribe el informe; los puntos los escribes tú, como funciones que no devuelven nada si todo va
bien y dicen qué falta si no.

    from comprobaciones import Lista

    lista = Lista()
    lista.anadir("aprobaciones", aprobaciones)
    lista.anadir("trazas", trazas)  # también vale una función async
    faltan = lista.ejecutar()
    print(lista.informe())
    sys.exit(1 if faltan else 0)

Cada punto se ejecuta aparte y rodeado de `try`: uno que revienta cuenta como falta,
con el nombre del error, y los demás siguen. Así la lista se completa de una en una
sin que se rompa el informe.

Pruebas de esta pieza en `tests/test_comprobaciones.py`.
"""

from __future__ import annotations

import asyncio
import inspect
import sys
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Resultado:
    """Lo que ha dado un punto: sin faltas, o la falta con su motivo."""

    nombre: str
    falta: str = ""

    @property
    def bien(self) -> bool:
        return not self.falta


class Lista:
    """Los puntos de la lista y su informe."""

    def __init__(self) -> None:
        self.puntos: list[tuple[str, Callable[[], object]]] = []
        self.resultados: list[Resultado] = []

    def anadir(self, nombre: str, punto: Callable[[], object]) -> None:
        """Añade un punto. Acepta una función normal o una `async def`."""
        if not callable(punto):
            raise TypeError("Un punto tiene que ser una función.")
        if any(n == nombre for n, _ in self.puntos):
            raise ValueError(f"El punto {nombre} está repetido.")
        self.puntos.append((nombre, punto))

    async def _ejecutar_uno(self, nombre: str, punto: Callable[[], object]) -> Resultado:
        try:
            valor = punto()
            if inspect.isawaitable(valor):
                valor = await valor
        except Exception as error:  # un punto roto es una falta, no un apagón
            return Resultado(nombre, f"la comprobación falla con {type(error).__name__}")
        return Resultado(nombre, "" if not valor else str(valor))

    def ejecutar(self) -> int:
        """Ejecuta todos los puntos y devuelve cuántos faltan."""
        self.resultados = [
            asyncio.run(self._ejecutar_uno(nombre, punto)) for nombre, punto in self.puntos
        ]
        return sum(not r.bien for r in self.resultados)

    def informe(self, ancho: int = 43) -> str:
        """La tabla: el nombre del punto y si falta algo."""
        lineas = [
            f"{r.nombre:<{ancho}}{'FALTA: ' + r.falta if r.falta else 'bien'}"
            for r in self.resultados
        ]
        lineas.append(f"Puntos sin resolver: {sum(not r.bien for r in self.resultados)}")
        return "\n".join(lineas)


def ejemplo() -> Lista:
    """Una lista de muestra: un punto que sale bien y otro que falta."""
    lista = Lista()
    lista.anadir("las comprobaciones se pueden añadir", lambda: "")
    lista.anadir("las pruebas del proyecto", lambda: "no hay pruebas")
    return lista


if __name__ == "__main__":
    muestra = ejemplo()
    codigo = muestra.ejecutar()
    print(muestra.informe())
    sys.exit(1 if codigo else 0)
