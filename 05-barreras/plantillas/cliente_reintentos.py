"""Un cliente con reintentos, registro y respuesta de reserva.

Lévalo a tu proyecto: las llamadas a un modelo fallan de vez en cuando, y no
todos los fallos merecen un reintento. `Reintentos` vuelve a intentar solo los
que le des, apunta cada intento con su duración y, si se agota, deja el caso
pendiente en vez de dejar al cliente sin respuesta.

    from cliente_reintentos import Reintentos

    cliente = Reintentos(intentos=3, reintentar=(ConnectionError, TimeoutError))
    texto = cliente.con_reserva(
        mis_preguntas, "Lo revisamos y te escribimos.", "¿Dónde está el pedido?"
    )
    print(cliente.resumen())

Pruebas de esta pieza en `tests/test_cliente_reintentos.py`.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable


@dataclass
class Intento:
    """Un intento de una operación, con su duración y su error."""

    operacion: str
    numero: int
    segundos: float
    error: str | None = None


@dataclass
class Pendiente:
    """Una operación que se agotó y hay que revisar a mano."""

    operacion: str
    intentos: int
    ultimo_error: str


class Reintentos:
    """Vuelve a intentar lo que tiene sentido y lo apunta todo."""

    def __init__(
        self,
        intentos: int = 3,
        espera: float = 0.0,
        reintentar: tuple[type[BaseException], ...] = (ConnectionError, TimeoutError),
    ):
        if intentos < 1:
            raise ValueError("Hay que hacer al menos un intento.")
        self.intentos = intentos
        self.espera = espera
        self.reintentar = reintentar
        self.historial: list[Intento] = []
        self.pendientes: list[Pendiente] = []

    def llamar(
        self,
        operacion: Callable[..., Any],
        *args: Any,
        nombre: str = "",
    ) -> Any:
        """Ejecuta `operacion` con sus reintentos y devuelve su resultado.

        Todo intento queda apuntado, falle como falle. Solo se repiten los
        errores que están en `reintentar`; el resto se lanza enseguida. Si se
        agotan los intentos, el caso queda como pendiente y sale el último error:
        quien llama decide qué responder.
        """
        etiqueta = nombre or getattr(operacion, "__name__", "operacion")
        ultimo: BaseException | None = None
        for numero in range(1, self.intentos + 1):
            inicio = time.perf_counter()
            try:
                resultado = operacion(*args)
            except Exception as error:
                self._anotar(etiqueta, numero, inicio, error)
                if not isinstance(error, self.reintentar):
                    raise
                ultimo = error
                if numero < self.intentos and self.espera:
                    time.sleep(self.espera * numero)
                continue
            self._anotar(etiqueta, numero, inicio, None)
            return resultado
        self.pendientes.append(
            Pendiente(
                operacion=etiqueta,
                intentos=self.intentos,
                ultimo_error=f"{type(ultimo).__name__}: {ultimo}",
            )
        )
        assert ultimo is not None
        raise ultimo

    def _anotar(
        self,
        operacion: str,
        numero: int,
        inicio: float,
        error: BaseException | None,
    ) -> None:
        self.historial.append(
            Intento(
                operacion=operacion,
                numero=numero,
                segundos=round(time.perf_counter() - inicio, 4),
                error=None if error is None else f"{type(error).__name__}: {error}",
            )
        )

    def con_reserva(
        self,
        operacion: Callable[..., Any],
        reserva: str,
        *args: Any,
        nombre: str = "",
    ) -> str:
        """Ejecuta `operacion` y, si se agota, devuelve `reserva`.

        La reserva no puede prometer nada: dice que se va a revisar el caso.
        """
        try:
            return str(self.llamar(operacion, *args, nombre=nombre))
        except Exception as error:  # noqa: BLE001 - el cliente se queda con la reserva
            return reserva

    def por_operacion(self) -> dict[str, int]:
        """Cuántos intentos hubo por operación."""
        conteo: dict[str, int] = {}
        for intento in self.historial:
            conteo[intento.operacion] = conteo.get(intento.operacion, 0) + 1
        return conteo

    def resumen(self) -> str:
        """Un resumen de intentos y pendientes."""
        lineas = [f"Intentos: {len(self.historial)}"]
        for operacion, veces in sorted(self.por_operacion().items()):
            lineas.append(f"  {operacion}: {veces}")
        lineas.append(f"Pendientes de revisión: {len(self.pendientes)}")
        for pendiente in self.pendientes:
            lineas.append(f"  {pendiente.operacion}: {pendiente.ultimo_error}")
        return "\n".join(lineas)

    def guardar(self, ruta: Path) -> Path:
        """Escribe los intentos y los pendientes en un JSONL."""
        with ruta.open("w", encoding="utf-8") as fichero:
            for intento in self.historial:
                fichero.write(json.dumps(asdict(intento), ensure_ascii=False) + "\n")
            for pendiente in self.pendientes:
                dato = json.dumps({"pendiente": asdict(pendiente)}, ensure_ascii=False)
                fichero.write(dato + "\n")
        return ruta


if __name__ == "__main__":
    # Una muestra sin llamar a nadie: dos fallos y un tercero que funciona.
    cliente = Reintentos(intentos=3, espera=0.0)
    fallos = {"veces": 0}

    def transporte_inestable(pedido_id: str) -> str:
        """Consulta el transportista. Falla dos veces y al tercero va."""
        fallos["veces"] += 1
        if fallos["veces"] < 3:
            raise ConnectionError("el transportista no responde")
        return f"Pedido {pedido_id}: Mensajería Sur."

    reserva = "Ahora mismo no puedo completar tu consulta. Lo revisamos."
    print(cliente.con_reserva(transporte_inestable, reserva, "56233"))
    print()
    print(cliente.resumen())