"""El registro de lo que hacen las herramientas de tus agentes.

Lévalo a tu proyecto: una herramienta puede leer, escribir o cobrar, y
conviene saber qué se pidió, cuándo y si salió bien. `envolver` devuelve la
misma función con un apuntamiento al lado, sin cambiar su firma ni su
docstring, así que sigue sirviendo para `@function_tool`.

    from auditoria import Registro

    registro = Registro(Path("registro_herramientas.jsonl"))
    consultar = registro.envolver(consultar_pedido, "consultar_pedido")
    ...
    print(registro.resumen())
    registro.guardar()

Pruebas de esta pieza en `tests/test_auditoria.py`.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from functools import wraps
from pathlib import Path
from typing import Any, Callable


@dataclass
class Llamada:
    """Una llamada a una herramienta, con su resultado."""

    herramienta: str
    argumentos: dict[str, Any]
    segundos: float
    salida: str | None = None
    error: str | None = None


class Registro:
    """Apunta cada llamada y la deja en un JSONL si le pasas una ruta."""

    def __init__(self, ruta: Path | None = None):
        self.ruta = ruta
        self.llamadas: list[Llamada] = []

    def envolver(
        self, funcion: Callable[..., str], nombre: str | None = None
    ) -> Callable[..., str]:
        """Devuelve `funcion` con un apuntamiento al lado.

        Si la función falla, la llamada se apunta con el error y la excepción
        sigue subiendo: el registro no esconde nada.
        """
        etiqueta = nombre or getattr(funcion, "__name__", "herramienta")

        @wraps(funcion)
        def envuelta(*args: Any, **kwargs: Any) -> str:
            inicio = time.perf_counter()
            llamada = Llamada(
                herramienta=etiqueta,
                argumentos={**dict(zip(_nombres(funcion, args), args)), **kwargs},
                segundos=0.0,
            )
            try:
                salida = funcion(*args, **kwargs)
            except Exception as error:
                llamada.segundos = round(time.perf_counter() - inicio, 4)
                llamada.error = f"{type(error).__name__}: {error}"
                self.llamadas.append(llamada)
                self._escribir(llamada)
                raise
            llamada.segundos = round(time.perf_counter() - inicio, 4)
            llamada.salida = str(salida)
            self.llamadas.append(llamada)
            self._escribir(llamada)
            return salida

        return envuelta

    def _escribir(self, llamada: Llamada) -> None:
        if self.ruta is None:
            return
        with self.ruta.open("a", encoding="utf-8") as fichero:
            fichero.write(json.dumps(asdict(llamada), ensure_ascii=False) + "\n")

    def por_herramienta(self) -> dict[str, int]:
        """Cuántas veces se llamó a cada herramienta."""
        conteo: dict[str, int] = {}
        for llamada in self.llamadas:
            conteo[llamada.herramienta] = conteo.get(llamada.herramienta, 0) + 1
        return conteo

    def fallos(self) -> list[Llamada]:
        """Las llamadas que terminaron en error."""
        return [llamada for llamada in self.llamadas if llamada.error]

    def resumen(self) -> str:
        """Un resumen corto para imprimir al terminar."""
        total = len(self.llamadas)
        segundos = round(sum(l.segundos for l in self.llamadas), 3)
        lineas = [f"Llamadas: {total} en {segundos} s"]
        for herramienta, veces in sorted(self.por_herramienta().items()):
            lineas.append(f"  {herramienta}: {veces}")
        for llamada in self.fallos():
            lineas.append(f"  fallo en {llamada.herramienta}: {llamada.error}")
        if not self.fallos():
            lineas.append("  sin errores")
        return "\n".join(lineas)

    def guardar(self) -> Path:
        """Vuelca el registro al fichero, si se le pasó una ruta."""
        if self.ruta is None:
            raise ValueError("El registro se creó sin ruta de fichero.")
        with self.ruta.open("w", encoding="utf-8") as fichero:
            for llamada in self.llamadas:
                fichero.write(json.dumps(asdict(llamada), ensure_ascii=False) + "\n")
        return self.ruta


def _nombres(funcion: Callable[..., Any], args: tuple[Any, ...]) -> list[str]:
    """Los nombres de los parámetros, para apuntar también los posicionales."""
    import inspect

    try:
        firma = inspect.signature(funcion)
    except (TypeError, ValueError):
        return [f"arg{indice}" for indice in range(len(args))]
    return [
        nombre
        for nombre, parametro in firma.parameters.items()
        if parametro.kind != parametro.VAR_KEYWORD
    ][: len(args)]


if __name__ == "__main__":
    # Una muestra sin llamar a nadie: una herramienta de lectura y otra que falla.
    registro = Registro()

    @registro.envolver
    def consultar_pedido(pedido_id: str) -> str:
        """Lee el estado de un pedido."""
        return f"Pedido {pedido_id}: Entregado."

    @registro.envolver
    def anular_pedido(pedido_id: str) -> str:
        """Anula un pedido. En la muestra, falla a propósito."""
        raise ConnectionError("el sistema de pedidos no responde")

    print(consultar_pedido("56128"))
    try:
        anular_pedido("56266")
    except ConnectionError as error:
        print("Error apuntado:", error)
    print()
    print(registro.resumen())