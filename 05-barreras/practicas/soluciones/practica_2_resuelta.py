"""Solución de la práctica 2: pedir revisión solo a partir de un importe.

Ejecuta las mismas comprobaciones que `practica_2.py`, con las funciones hechas.

    uv run python 05-barreras/practicas/soluciones/practica_2_resuelta.py
"""

import sys
from pathlib import Path

from agents import Agent
from agents.decorators import tool

# La práctica y la solución comparten la lista de pagos, el límite y el bucle.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import practica_2  # noqa: E402
from practica_2 import LIMITE, PAGOS, ejecutar  # noqa: E402


def necesita_aprobacion(ctx: object, args: dict, call_id: str) -> bool:
    importe = float(args.get("importe", 0))
    return importe > LIMITE


@tool(needs_approval=necesita_aprobacion)
def reembolsar(pedido_id: str, importe: float) -> str:
    """Reembolsa el importe solicitado."""
    PAGOS.append((pedido_id, importe))
    return f"Reembolsados {importe:.2f} € en {pedido_id}."


def crear_agente(modelo: object) -> Agent:
    return Agent(
        name="Devoluciones",
        instructions=(
            "Usa reembolsar para cada solicitud de reembolso. Responde en una "
            "frase y, si la solicitud se rechaza, aclara que no se ejecutó."
        ),
        model=modelo,
        tools=[reembolsar],
    )


# El bucle de la práctica llama a su propia crear_agente: aquí se cambia la suya.
practica_2.crear_agente = crear_agente


if __name__ == "__main__":
    revision, pagos = ejecutar(28.90, "aprobar")
    assert revision is False, "Con 28,90 € no hay pausa"
    assert pagos == [("56128", 28.90)], "Y el reembolso se ejecutó"

    revision, pagos = ejecutar(153.85, "aprobar")
    assert revision is True, "Con 153,85 € hay pausa"
    assert pagos == [("56128", 153.85)], "Aprobada, se ejecuta el reembolso"

    revision, pagos = ejecutar(250.00, "rechazar")
    assert revision is True
    assert pagos == [], "Rechazado, no se ejecuta nada"

    print("Práctica 2 resuelta: solo lo grande espera a una persona")