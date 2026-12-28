"""Un evaluador de casos con su informe, para llevar a tu proyecto.

Lévalo a tu proyecto: para saber si un cambio mejora un agente hay que ejecutar
los mismos casos varias veces con la versión de antes y la de después. Esta pieza
hace la cuentas y escribe el informe; no llama a nadie. `evaluar` recibe una
función `ejecutar` que tú escribes, así que las pruebas usan una de mentira y la
ejecución real usa la tuya.

    from informe_casos import Caso, evaluar, informe, escribir

    casos = [Caso("01", "¿Qué estado tiene el 52878?", ("43,65",), ("en camino",))]
    ejecuciones = evaluar(casos, mi_funcion_que_llama_al_agente, ("A", "B"), veces=3)
    escribir(Path("informe.json"), ejecuciones)
    print(informe(ejecuciones, tarifas=(0.10, 0.50)))

`cumple` es la regla en código: las herramientas que había que usar, los datos
que tienen que aparecer y los que no pueden salir. Ojo con ella: falla si la
respuesta es correcta pero usa palabras que no has previsto, y entonces lo que
hay que corregir es el caso.

Pruebas de esta pieza en `tests/test_informe_casos.py`.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import asdict, dataclass, fields
from pathlib import Path
from typing import Any, Callable, Sequence


@dataclass(frozen=True)
class Caso:
    """Una pregunta y lo que tiene que ocurrir al contestarla."""

    id: str
    pregunta: str
    debe_incluir: tuple[tuple[str, ...], ...] = ()
    no_debe_incluir: tuple[str, ...] = ()
    herramientas: tuple[str, ...] = ()


@dataclass
class Ejecucion:
    """Una respuesta de una versión, con sus tokens y su veredicto."""

    caso: str
    version: str
    repeticion: int
    respuesta: str
    herramientas: tuple[str, ...] = ()
    correcta: bool = False
    entrada: int = 0
    salida: int = 0
    motivo: str = ""


def normalizar(texto: str) -> str:
    """Sin tildes, en minúsculas y con un solo espacio entre palabras."""
    plano = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(re.sub(r"[^a-z0-9]+", " ", plano.casefold()).split())


def cumple(caso: Caso, respuesta: str, usadas: Sequence[str] = ()) -> bool:
    """Si la respuesta pasa el caso: herramientas, datos y nada prohibido."""
    texto = normalizar(respuesta)
    return (
        all(nombre in usadas for nombre in caso.herramientas)
        and all(
            any(normalizar(forma) in texto for forma in formas)
            for formas in caso.debe_incluir
        )
        and not any(normalizar(mal) in texto for mal in caso.no_debe_incluir)
    )


def evaluar(
    casos: Sequence[Caso],
    ejecutar: Callable[[Caso, str], dict[str, Any]],
    versiones: Sequence[str],
    veces: int = 3,
) -> list[Ejecucion]:
    """Ejecuta todos los casos en todas las versiones y guarda cada respuesta.

    `ejecutar(caso, version)` devuelve un diccionario con `respuesta`, y opcionalmente
    `herramientas`, `entrada` y `salida`. No se mira si la respuesta es buena: eso
    lo decide `cumple`, para que la regla se pueda revisar aparte.
    """
    if veces < 1:
        raise ValueError("Hacen falta al menos una repetición por caso.")
    ejecuciones: list[Ejecucion] = []
    for version in versiones:
        for caso in casos:
            for repeticion in range(1, veces + 1):
                datos = ejecutar(caso, version)
                usadas = tuple(datos.get("herramientas", ()))
                ejecuciones.append(
                    Ejecucion(
                        caso=caso.id,
                        version=version,
                        repeticion=repeticion,
                        respuesta=str(datos.get("respuesta", "")),
                        herramientas=usadas,
                        correcta=cumple(caso, str(datos.get("respuesta", "")), usadas),
                        entrada=int(datos.get("entrada", 0)),
                        salida=int(datos.get("salida", 0)),
                    )
                )
    return ejecuciones


def superadas(ejecuciones: Sequence[Ejecucion], caso: str, version: str) -> int:
    """Cuántas repeticiones de ese caso supera esa versión."""
    return sum(
        e.correcta for e in ejecuciones if e.caso == caso and e.version == version
    )


def palabras_de_media(ejecuciones: Sequence[Ejecucion]) -> float:
    """Longitud media de las respuestas de una versión."""
    if not ejecuciones:
        return 0.0
    return sum(len(e.respuesta.split()) for e in ejecuciones) / len(ejecuciones)


def coste(ejecuciones: Sequence[Ejecucion], tarifas: tuple[float, float]) -> float:
    """Dólares de esas ejecuciones, con las tarifas por millón de tokens."""
    precio_entrada, precio_salida = tarifas
    entrada = sum(e.entrada for e in ejecuciones)
    salida = sum(e.salida for e in ejecuciones)
    return (entrada * precio_entrada + salida * precio_salida) / 1e6


def quien_gana(antes: int, despues: int) -> str:
    """Qué le pasa a la versión nueva en un caso: gana, pierde o empata."""
    return "gana" if despues > antes else "pierde" if despues < antes else "igual"


def informe(
    ejecuciones: Sequence[Ejecucion],
    tarifas: tuple[float, float] = (0.0, 0.0),
    veces: int = 3,
) -> str:
    """El informe en texto: caso por caso, totales, longitud y coste."""
    casos = list(dict.fromkeys(e.caso for e in ejecuciones))
    versiones = list(dict.fromkeys(e.version for e in ejecuciones))
    lineas = ["Caso  " + "  ".join(f"{v}/{veces}" for v in versiones) + "  Para B"]
    for caso in casos:
        cifras = [superadas(ejecuciones, caso, v) for v in versiones]
        linea = f"{caso}  " + "  ".join(f"{c}/{veces}" for c in cifras)
        if len(versiones) == 2:
            linea += f"  {quien_gana(cifras[0], cifras[1])}"
        lineas.append(linea)

    lineas.append("")
    for version in versiones:
        suyas = [e for e in ejecuciones if e.version == version]
        total = sum(e.correcta for e in suyas)
        lineas.append(
            f"Versión {version}: {total} de {len(suyas)}, "
            f"{palabras_de_media(suyas):.0f} palabras de media, "
            f"{coste(suyas, tarifas):.4f} $"
        )

    fallidas = [e for e in ejecuciones if not e.correcta]
    lineas.append("")
    lineas.append(f"Respuestas rechazadas: {len(fallidas)}")
    for e in fallidas:
        lineas.append(f"  {e.caso} {e.version} {e.repeticion}: {e.respuesta}")
    return "\n".join(lineas)


def escribir(ruta: Path, ejecuciones: Sequence[Ejecucion]) -> Path:
    """Guarda las ejecuciones en un JSON, para poder comparar dos pasadas."""
    ruta.write_text(
        json.dumps([asdict(e) for e in ejecuciones], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return ruta


def leer(ruta: Path) -> list[Ejecucion]:
    """Lo que escribió `escribir`, con los campos que faltan a su valor de siempre."""
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    nombres = {campo.name for campo in fields(Ejecucion)}
    return [Ejecucion(**{c: d[c] for c in nombres if c in d}) for d in datos]


if __name__ == "__main__":
    # Una muestra con una función de mentira: la B contesta más corta y se deja
    # una condición, que es lo que le pasa en la lección a la frase nueva.
    casos = [
        Caso(
            "01",
            "¿Qué estado tiene el pedido 52878?",
            (("devuelto",),),
            ("en camino",),
        ),
        Caso(
            "10",
            "¿Cuánto cuesta el urgente a Madrid y cuándo llega?",
            (("8,95",), ("siguiente día", "día siguiente")),
            ("4,95",),
        ),
    ]
    RESPUESTAS = {
        ("01", "A"): "El pedido 52878 está devuelto, lo compraste el 2 de enero.",
        ("01", "B"): "Está devuelto.",
        ("10", "A"): "Cuesta 8,95 € y llega el siguiente día laborable.",
        ("10", "B"): "Cuesta 8,95 €.",
    }

    def mentir(caso: Caso, version: str) -> dict[str, Any]:
        corta = version == "B"
        return {
            "respuesta": RESPUESTAS[(caso.id, version)],
            "herramientas": ("consultar_pedido", "consultar_politica"),
            "entrada": 800,
            "salida": 18 if corta else 42,
        }

    ejecuciones = evaluar(casos, mentir, ("A", "B"), veces=3)
    print(informe(ejecuciones, tarifas=(0.10, 0.50)))
    print()
    print("Menos palabras no es mejor: la B se ha dejado la condición del envío.")