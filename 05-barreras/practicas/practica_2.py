"""Práctica 2: pedir revisión solo a partir de un importe.

Los reembolsos pequeños se ejecutan solos; los grandes esperan a una persona.
Quién decide eso es una función, no una instrucción. Te faltan dos piezas.

1. `necesita_aprobacion(ctx, args, call_id)`: `True` si el importe del
   argumento supera 100 €. Recibe tres cosas y devuelve un booleano.
2. `crear_agente(modelo)`: un `Agent` con nombre "Devoluciones", unas
   instrucciones y la herramienta `reembolsar`, ya marcada con
   `needs_approval=necesita_aprobacion`.

`ejecutar(importe, decision)` ya está hecho: lanza la solicitud con un modelo
simulado y, si hay pausa, la aprueba o la rechaza según `decision`.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 05-barreras/practicas/practica_2.py

No gasta saldo. La solución está en `soluciones/practica_2_resuelta.py`.
"""

from agents import Agent, RunConfig, Runner
from agents.decorators import tool
from agents.testing import ScriptedModel, assistant_message, function_call

PAGOS: list[tuple[str, float]] = []
LIMITE = 100.0
CONFIG = RunConfig(tracing_disabled=True)


def necesita_aprobacion(ctx: object, args: dict, call_id: str) -> bool:
    """True si el importe de la llamada supera el límite."""
    raise NotImplementedError("Falta escribir necesita_aprobacion().")


@tool(needs_approval=necesita_aprobacion)
def reembolsar(pedido_id: str, importe: float) -> str:
    """Reembolsa el importe solicitado. Ya está hecho."""
    PAGOS.append((pedido_id, importe))
    return f"Reembolsados {importe:.2f} € en {pedido_id}."


def crear_agente(modelo: object) -> Agent:
    """El agente con su herramienta y su revisión."""
    raise NotImplementedError("Falta escribir crear_agente().")


def ejecutar(importe: float, decision: str) -> tuple[bool, list]:
    """Lanza la solicitud y resuelve la pausa. Ya está hecho.

    Devuelve si hubo revisión y la lista de pagos ejecutados hasta el momento.
    """
    PAGOS.clear()
    modelo = ScriptedModel(
        [
            [
                function_call(
                    "reembolsar",
                    {"pedido_id": "56128", "importe": importe},
                    call_id="c1",
                )
            ],
            [assistant_message("Decisión procesada.")],
        ]
    )
    agente = crear_agente(modelo)
    pausa = Runner.run_sync(
        agente, f"Reembolsa {importe} € del pedido 56128.", run_config=CONFIG
    )
    hubo_revision = bool(pausa.interruptions)
    estado = pausa.to_state()
    for item in pausa.interruptions:
        if decision == "aprobar":
            estado.approve(item)
        else:
            estado.reject(item, rejection_message="Rechazado: lo revisa una persona.")
    if hubo_revision:
        Runner.run_sync(agente, estado, run_config=CONFIG)
    return hubo_revision, list(PAGOS)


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

    print("Práctica 2 superada: solo lo grande espera a una persona")
