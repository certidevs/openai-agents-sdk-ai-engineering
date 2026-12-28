"""Un evaluador de clasificaciones y su informe.

Lévalo a tu proyecto: clasificar mensajes es fácil de demostrar y difícil de
sostener. Esta pieza compara lo que devolvió tu agente con lo que una persona
puso a cada mensaje y escribe un informe con la exactitud por categoría, los
casos que fallaron y los que no se pudieron clasificar.

No llama a la API: `evaluar` recibe una función `ejecutar` que tú escribes. Así
las pruebas usan una función de mentira y la ejecución real usa la tuya.

    from evaluador import evaluar, leer_casos, informar

    filas = leer_casos(Path("datos/casos.csv"))
    informe = evaluar(filas, mi_funcion_que_llama_al_agente)
    print(informar(informe))

Pruebas de esta pieza en `tests/test_evaluador.py`.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

CATEGORIAS = ("envio", "devolucion", "garantia", "producto", "cobro")


@dataclass
class Caso:
    """Un mensaje y la etiqueta que puso una persona."""

    mensaje_id: int
    texto: str
    categoria: str
    urgencia: str


@dataclass
class Prediccion:
    """Lo que devolvió el agente para un mensaje."""

    categoria: str
    urgencia: str


@dataclass
class Informe:
    total: int
    categoria_ok: int
    urgencia_ok: int
    categorias_raras: list[int] = field(default_factory=list)
    fallidos: list[dict] = field(default_factory=list)
    sin_respuesta: list[int] = field(default_factory=list)

    @property
    def acierto_categoria(self) -> float:
        if not self.total:
            return 0.0
        return round(100 * self.categoria_ok / self.total, 1)

    @property
    def acierto_urgencia(self) -> float:
        if not self.total:
            return 0.0
        return round(100 * self.urgencia_ok / self.total, 1)

    def a_dict(self) -> dict:
        return {
            "total": self.total,
            "acierto_categoria": self.acierto_categoria,
            "acierto_urgencia": self.acierto_urgencia,
            "categorias_no_previstas": self.categorias_raras,
            "sin_respuesta": self.sin_respuesta,
            "fallidos": self.fallidos,
        }


def leer_casos(ruta: Path) -> list[Caso]:
    """Lee un CSV con `mensaje_id`, `texto`, `categoria` y `urgencia`."""
    with ruta.open(encoding="utf-8", newline="") as fichero:
        return [
            Caso(
                mensaje_id=int(fila["mensaje_id"]),
                texto=fila["texto"],
                categoria=fila["categoria"],
                urgencia=fila["urgencia"],
            )
            for fila in csv.DictReader(fichero)
        ]


def evaluar(
    casos: list[Caso],
    ejecutar: Callable[[Caso], Prediccion | None],
) -> Informe:
    """Pasa los casos por `ejecutar` y devuelve el informe.

    `ejecutar` devuelve una `Prediccion` o `None` si no quiso contestar. Si
    lanza una excepción, el caso se queda como sin respuesta y el resto sigue.
    """
    informe = Informe(total=len(casos), categoria_ok=0, urgencia_ok=0)
    for caso in casos:
        try:
            prediccion = ejecutar(caso)
        except Exception:  # noqa: BLE001 - un caso roto no para el informe
            prediccion = None
        if prediccion is None:
            informe.sin_respuesta.append(caso.mensaje_id)
            informe.fallidos.append(
                {
                    "mensaje_id": caso.mensaje_id,
                    "esperado": caso.categoria,
                    "obtenido": None,
                    "urgencia_esperada": caso.urgencia,
                    "urgencia_obtenida": None,
                }
            )
            continue
        if prediccion.categoria not in CATEGORIAS:
            informe.categorias_raras.append(caso.mensaje_id)
        acierto = prediccion.categoria == caso.categoria
        informe.categoria_ok += acierto
        informe.urgencia_ok += prediccion.urgencia == caso.urgencia
        if not acierto or prediccion.urgencia != caso.urgencia:
            informe.fallidos.append(
                {
                    "mensaje_id": caso.mensaje_id,
                    "esperado": caso.categoria,
                    "obtenido": prediccion.categoria,
                    "urgencia_esperada": caso.urgencia,
                    "urgencia_obtenida": prediccion.urgencia,
                }
            )
    return informe


def informar(informe: Informe) -> str:
    """El informe en texto, para leerlo por pantalla."""
    lineas = [
        f"Mensajes evaluados: {informe.total}",
        f"Categoría correcta: {informe.acierto_categoria}%",
        f"Urgencia correcta: {informe.acierto_urgencia}%",
        f"Sin respuesta: {len(informe.sin_respuesta)}",
        f"Categorías no previstas: {len(informe.categorias_raras)}",
        "Fallidos:",
    ]
    for fallo in informe.fallidos:
        lineas.append(
            "  mensaje {mensaje_id}: esperado {esperado}/{urgencia_esperada}, "
            "obtenido {obtenido}/{urgencia_obtenida}".format(**fallo)
        )
    if not informe.fallidos:
        lineas.append("  ninguno")
    return "\n".join(lineas)


def guardar(informe: Informe, ruta: Path) -> Path:
    """Escribe el informe en JSON, para guardarlo junto a la ejecución."""
    ruta.write_text(
        json.dumps(informe.a_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return ruta


if __name__ == "__main__":
    # Una ejecución de muestra, sin llamar a la API: la clasificación la pone una
    # función de mentira para que se vea el informe entero.
    casos = [
        Caso(1, "Mi pedido lleva una semana parado", "envio", "alta"),
        Caso(2, "Quiero cambiar la talla", "devolucion", "normal"),
        Caso(3, "La cremallera se rompió", "garantia", "normal"),
        Caso(4, "Me han cobrado dos veces", "cobro", "alta"),
    ]

    def mentira(caso: Caso) -> Prediccion | None:
        if caso.mensaje_id == 4:
            return None
        return Prediccion(
            categoria=caso.categoria if caso.mensaje_id != 3 else "producto",
            urgencia=caso.urgencia,
        )

    print(informar(evaluar(casos, mentira)))