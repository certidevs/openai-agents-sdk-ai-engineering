"""Un almacén de conversaciones para llevar a tu proyecto.

Lévalo a tu proyecto: el identificador de una conversación decide qué historial
se lee, y no hay que aceptarlo tal cual lo manda el navegador. `Memoria` es una
capa fina sobre `SQLiteSession` que hace tres cosas que siempre hacen falta:

- `abrir(cliente, chat)` deriva un identificador del cliente y del chat, para que
  dos clientes no puedan leerse la conversación por repetir un identificador.
- `recortar_por_turnos` deja los últimos N turnos enteros, que es lo que
  necesita `session_input_callback`: el límite del SDK cuenta elementos y puede
  partir un turno por la mitad.
- `deshacer_turno` quita elementos hasta llegar al mensaje del cliente, que es lo
  que hay que hacer cuando el cliente corrige lo que dijo hace un momento.

    from memoria import Memoria, recortar_por_turnos

    memoria = Memoria("conversaciones.db")
    sesion = memoria.abrir(cliente="7f3a", chat="web-101")
    elementos = await sesion.get_items()
    entrada = recortar_por_turnos(elementos, turnos=6)
    await memoria.deshacer_turno(sesion)

Pruebas de esta pieza en `tests/test_memoria.py`.
"""

from __future__ import annotations

import hashlib
from collections import Counter
from pathlib import Path
from typing import Any

from agents import RunConfig, SQLiteSession


def identificador(cliente: str, chat: str) -> str:
    """Un identificador de conversación que no se puede adivinar ni repetir.

    Sale dlos que tú conoces, así que si dos clientes mandan el
    mismo identificador por la web no comparten historial.
    """
    if not cliente or not chat:
        raise ValueError("Hacen falta cliente y chat para abrir una conversación.")
    semilla = f"{cliente}:{chat}".encode("utf-8")
    return hashlib.sha256(semilla).hexdigest()[:32]


def es_turno(elemento: dict[str, Any]) -> bool:
    """Si el elemento empieza un turno: es un mensaje del cliente."""
    return elemento.get("role") == "user"


def recortar_por_turnos(
    elementos: list[dict[str, Any]], turnos: int = 6
) -> list[dict[str, Any]]:
    """Los últimos `turnos` turnos enteros, sin partir ninguno.

    Un turno empieza en su mensaje del cliente y termina donde empieza el
    siguiente. Si hay menos turnos que el límite, salen todos.
    """
    if turnos < 1:
        raise ValueError("El límite de turnos tiene que ser de al menos uno.")
    posiciones = [i for i, e in enumerate(elementos) if es_turno(e)]
    if not posiciones:
        return []
    if len(posiciones) <= turnos:
        return list(elementos)
    return list(elementos[posiciones[-turnos]:])


def contar(elementos: list[dict[str, Any]]) -> dict[str, int]:
    """Cuántos elementos hay de cada tipo, en el orden en que aparecen."""
    return dict(Counter(e.get("role") or e.get("type", "?") for e in elementos))


class Memoria:
    """Abre, mide y limpia conversaciones guardadas en un fichero."""

    def __init__(self, fichero: str | Path = "conversaciones.db"):
        self.fichero = Path(fichero)

    def abrir(self, cliente: str, chat: str) -> SQLiteSession:
        """La sesión de esa conversación, con un identificador derivado."""
        return SQLiteSession(identificador(cliente, chat), self.fichero)

    async def elementos(self, sesion: SQLiteSession) -> list[dict[str, Any]]:
        """Lo que hay guardado, en orden."""
        return await sesion.get_items()

    async def tipos(self, sesion: SQLiteSession) -> dict[str, int]:
        """El recuento de tipos de lo que hay guardado."""
        return contar(await self.elementos(sesion))

    async def deshacer_turno(self, sesion: SQLiteSession) -> int:
        """Quita el último turno entero y devuelve cuántos elements ha borrado.

        Para el mensaje del cliente: si la conversación está vacía, no borra nada.
        """
        borrados = 0
        while elemento := await sesion.pop_item():
            borrados += 1
            if es_turno(elemento):
                break
        return borrados

    async def borrar(self, sesion: SQLiteSession) -> None:
        """Borra esa conversación sin tocar las demás."""
        await sesion.clear_session()

    def entrada_limitada(self, sesion: SQLiteSession, turnos: int = 6) -> RunConfig:
        """Un `RunConfig` que recorta la conversación por turnos enteros.

        El callback del SDK recibe lo que hay guardado y lo que llega en este
        turno, y devuelve lo que se manda al modelo. Aquí se recortan los
        anteriores y el turno nuevo entra entero.
        """

        def recorte(
            historial: list[dict[str, Any]], nuevos: list[dict[str, Any]]
        ) -> list[dict[str, Any]]:
            return [*recortar_por_turnos(historial, turnos), *nuevos]

        return RunConfig(session_input_callback=recorte)


async def mostrar() -> None:
    """Una muestra sin llamar a nadie: se escriben elementos a mano."""
    memoria = Memoria(":memory:")
    sesion = memoria.abrir(cliente="7f3a", chat="web-101")
    await sesion.add_items(
        [
            {"role": "user", "content": "Calzo un 43."},
            {"role": "assistant", "content": "Anotado."},
            {"role": "user", "content": "¿Y el envío a Canarias?"},
            {"role": "assistant", "content": "De 5 a 8 días laborables."},
            {"role": "user", "content": "Perdón, quería decir Baleares."},
        ]
    )
    print("Guardado:", await memoria.tipos(sesion))
    print("Identificador:", identificador("7f3a", "web-101")[:16], "...")
    print("Otro cliente:", identificador("b1c2", "web-101")[:16], "...")
    print("Con un turno:", recortar_por_turnos(await memoria.elementos(sesion), turnos=1))
    borrados = await memoria.deshacer_turno(sesion)
    print(f"Elementos del turno deshecho: {borrados}. Queda: {await memoria.tipos(sesion)}")
    await memoria.borrar(sesion)
    print("Tras borrar:", await memoria.tipos(sesion))


if __name__ == "__main__":
    import asyncio

    asyncio.run(mostrar())