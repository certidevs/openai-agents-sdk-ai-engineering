"""El reparto de la bandeja por reglas, sin gastar una llamada.

Lévalo a tu proyecto: antes de poner un agente a elegir a quién derivar,
prueba a escribir el reparto con código. Es más barato, se puede probar y se
explica en una reunión. `Repartidor` guarda las reglas, dice a qué área va cada
mensaje y cuenta cómo se repartió la bandeja.

    from repartidor import Repartidor

    repartidor = Repartidor({
        "Pedidos": ("pedido", "envío", "seguimiento", "factura"),
        "Devoluciones": ("devolución", "devolucion", "cambio", "reembolso"),
    })
    print(repartidor.area_de("Quiero devolver el pedido 56128"))
    print(repartidor.resumen())

`repartir` no llama a nadie: recibe una función `ejecutar` que tú escribes con
tu agente, y así las pruebas usan una de mentira.

Pruebas de esta pieza en `tests/test_repartidor.py`.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import Callable


def normalizar(texto: str) -> str:
    """Quita acentos y pasa a minúsculas, para que "devolución" y "devolucion" valgan."""
    sin_tildes = "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto.casefold())
        if not unicodedata.combining(caracter)
    )
    return sin_tildes


@dataclass
class Reparto:
    """El área elegida para un mensaje y por qué."""

    mensaje_id: int
    texto: str
    area: str
    regla: str


class Repartidor:
    """Un reparto por palabras clave, con área por defecto."""

    def __init__(
        self,
        reglas: dict[str, tuple[str, ...]],
        por_defecto: str = "Tienda",
    ):
        if not reglas:
            raise ValueError("El reparto necesita al menos una regla.")
        self.reglas = {
            area: tuple(normalizar(palabra) for palabra in palabras)
            for area, palabras in reglas.items()
        }
        self.por_defecto = por_defecto
        self.repartos: list[Reparto] = []

    def area_de(self, texto: str) -> str:
        """El área a la que va el mensaje.

        Gana la regla con más palabras encontradas y, en un empate, la que se
        declaró primero. Si ninguna acierta, se usa el área por defecto.
        """
        buscado = normalizar(texto)
        elegida, encontradas = self.por_defecto, 0
        for area, palabras in self.reglas.items():
            aciertos = sum(1 for palabra in palabras if palabra in buscado)
            if aciertos > encontradas:
                elegida, encontradas = area, aciertos
        return elegida

    def clasificar(self, mensaje_id: int, texto: str) -> Reparto:
        """Apunta el reparto de un mensaje y lo devuelve."""
        area = self.area_de(texto)
        reparto = Reparto(
            mensaje_id=mensaje_id,
            texto=texto,
            area=area,
            regla="por defecto" if area == self.por_defecto else "palabras clave",
        )
        self.repartos.append(reparto)
        return reparto

    def repartir(
        self, mensajes: list[tuple[int, str]], ejecutar: Callable[[Reparto], str] | None = None
    ) -> list[tuple[int, str]]:
        """Reparte la bandeja y, si le pasas `ejecutar`, la ejecuta cada mensaje."""
        resultados = []
        for mensaje_id, texto in mensajes:
            reparto = self.clasificar(mensaje_id, texto)
            if ejecutar is not None:
                resultados.append((mensaje_id, ejecutar(reparto)))
        return resultados

    def por_area(self) -> dict[str, int]:
        """Cuántos mensajes fueron a cada área."""
        conteo: dict[str, int] = {}
        for reparto in self.repartos:
            conteo[reparto.area] = conteo.get(reparto.area, 0) + 1
        return conteo

    def resumen(self) -> str:
        """Un resumen de la bandeja repartida."""
        total = len(self.repartos)
        lineas = [f"Mensajes repartidos: {total}"]
        for area, veces in sorted(self.por_area().items()):
            lineas.append(f"  {area}: {veces}")
        sin_regla = [r.mensaje_id for r in self.repartos if r.regla == "por defecto"]
        lineas.append(f"  Sin regla concreta: {len(sin_regla)}")
        return "\n".join(lineas)


if __name__ == "__main__":
    # Una bandeja de muestra, sin llamar a nadie.
    repartidor = Repartidor(
        {
            "Pedidos": ("pedido", "envio", "seguimiento", "factura", "cobro"),
            "Devoluciones": (
                "devolucion",
                "devoluciones",
                "cambio",
                "cambiar",
                "reembolso",
                "garantia",
            ),
        }
    )
    bandeja = [
        (1, "Mi pedido 56128 sigue sin llegar"),
        (2, "Quiero cambiar las zapatillas por una talla 42"),
        (3, "¿Qué talla me recomiendo para las botas?"),
        (4, "Me han cobrado dos veces el mismo pedido"),
    ]
    repartidor.repartir(bandeja)
    print(repartidor.resumen())