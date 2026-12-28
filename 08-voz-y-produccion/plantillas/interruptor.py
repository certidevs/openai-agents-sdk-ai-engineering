"""El interruptor de apagado y la respuesta de reserva, para llevar a tu proyecto.

Lévalo a tu proyecto: un sábado por la mañana no quieres tocar código ni desplegar,
y cuando algo va mal necesitas parar y decirlo. Esta pieza tiene dos cosas: un
interruptor que es un fichero, que se crea con `apagar()` y se borra con `encender()`,
y `atender`, que mira el interruptor en cada petición y, si el tuyo revienta, deja
constancia y contesta la reserva.

    from interruptor import Interruptor, atender

    interruptor = Interruptor(Path("apagado"))
    destino, texto = await atender(
        interruptor,
        "Hoy te contesta una persona del equipo.",
        lambda mensaje: mi_agente.atender(mensaje),  # devuelve el texto
    )
    if destino == "reserva":
        registrar(texto)

La reserva no promete fechas ni gestiones, y cada petición parada queda apuntada:
`registrar` escribe una línea por parada, con su motivo, para saber cuántas se hicieron
y por qué. Ninguna parte llama a la API: la función que atiende te la pones tú.

Pruebas de esta pieza en `tests/test_interruptor.py`.
"""

from __future__ import annotations

import asyncio
import json
import logging
import tempfile
from datetime import datetime
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

RESERVA = "Hoy te contesta una persona del equipo."


def ahora() -> str:
    """La hora local, con segundos: la que se apunta en el registro."""
    return datetime.now().isoformat(timespec="seconds")


@dataclass(frozen=True)
class Interruptor:
    """Un fichero: si existe, el sistema está apagado."""

    ruta: Path

    @property
    def apagado(self) -> bool:
        return self.ruta.exists()

    def apagar(self) -> None:
        self.ruta.touch()

    def encender(self) -> None:
        self.ruta.unlink(missing_ok=True)


def registrar(ruta: Path, entrada: dict) -> None:
    """Añade una línea al registro de lo que se ha parado."""
    with Path(ruta).open("a", encoding="utf-8") as fichero:
        fichero.write(json.dumps(entrada, ensure_ascii=False) + "\n")


async def atender(
    interruptor: Interruptor,
    reserva: str,
    quien_atiende: Callable[[str], object],
    mensaje: str = "",
    registro: Path | None = None,
) -> tuple[str, str]:
    """Devuelve el destino (enviar, reserva...) y el texto, sin dejar salir un fallo."""
    if interruptor.apagado:
        if registro is not None:
            registrar(registro, {"motivo": "apagado", "hora": ahora()})
        return "reserva", reserva
    try:
        resultado = quien_atiende(mensaje)
        if hasattr(resultado, "__await__"):
            resultado = await resultado
        return "enviar", str(resultado)
    except Exception as error:
        logging.warning("reserva por %s", type(error).__name__)
        if registro is not None:
            registrar(
                registro,
                {"motivo": type(error).__name__, "hora": ahora()},
            )
        return "reserva", reserva


async def _demo() -> None:
    """El interruptor en los tres estados y el fallo que se queda dentro."""
    with tempfile.TemporaryDirectory() as carpeta:
        interruptor = Interruptor(Path(carpeta) / "apagado")
        registro = Path(carpeta) / "paradas.jsonl"
        print(f"arrancado: apagado = {interruptor.apagado}")
        print(await atender(interruptor, RESERVA, lambda _: "Tu pedido sale hoy.", "hola", registro))

        def falla(mensaje: str) -> str:
            raise TimeoutError("el modelo no responde")

        print(await atender(interruptor, RESERVA, falla, "hola", registro))
        interruptor.apagar()
        print(f"apagado: apagado = {interruptor.apagado}")
        print(await atender(interruptor, RESERVA, lambda _: "nunca se llama", "hola", registro))
        interruptor.encender()
        print(f"otra vez encendido: apagado = {interruptor.apagado}")
        print("registro:", registro.read_text(encoding="utf-8").strip().splitlines())


if __name__ == "__main__":
    asyncio.run(_demo())
