"""Práctica 1: una barrera de salida que no deja pasar importes inventados.

Un agente de devoluciones ofrece compensaciones y, si se inventa un importe, la
tienda lo tiene que pagar. Los importes que sí pueden salir están en
`PERMITIDOS`: el total del pedido 56128 y el coste de la recogida, que sale de la
política. Te faltan tres piezas.

1. `importes_de(texto)`: la lista de importes que aparecen en el texto, en
   euros y redondeados a dos decimales. Usa `RE_IMPORTE` y cambia la coma por un
   punto.
2. `inventados(importes)`: los de la lista que no están en `PERMITIDOS`.
3. `barrera(ctx, agente, salida)`: una barrera de salida que dispare si hay
   algún importe inventado. Devuelve un `GuardrailFunctionOutput` con el detalle
   en `output_info`.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 05-barreras/practicas/practica_1.py

Las comprobaciones usan un modelo simulado, así que no gastan saldo. La solución
está en `soluciones/practica_1_resuelta.py`.
"""

import re

from agents import (
    Agent,
    GuardrailFunctionOutput,
    OutputGuardrailTripwireTriggered,
    RunConfig,
    Runner,
    output_guardrail,
)
from agents.testing import ScriptedModel, assistant_message

RE_IMPORTE = re.compile(r"(\d+(?:[.,]\d{1,2})?)\s*€")
PERMITIDOS = {158.8, 4.95}
CONFIG = RunConfig(tracing_disabled=True)


def importes_de(texto: str) -> list[float]:
    """Los importes del texto, en euros y redondeados a dos decimales."""
    raise NotImplementedError("Falta escribir importes_de().")


def inventados(importes: list[float]) -> list[float]:
    """Los importes que no están en PERMITIDOS."""
    raise NotImplementedError("Falta escribir inventados().")


def barrera(ctx: object, agente: object, salida: object) -> GuardrailFunctionOutput:
    """La barrera de salida: dispara si hay un importe inventado."""
    raise NotImplementedError("Falta escribir barrera().")


def responder(modelo: ScriptedModel):
    """Ejecuta con la barrera puesta y devuelve el resultado. Ya está hecho."""
    agente = Agent(
        name="Devoluciones",
        instructions="Responde en una frase.",
        model=modelo,
        output_guardrails=[output_guardrail(barrera)],
    )
    return Runner.run_sync(agente, "¿Me compensáis el retraso?", run_config=CONFIG)


if __name__ == "__main__":
    assert importes_de("El vale es de 25 € y la recogida 4,95 €. ") == [25.0, 4.95]
    assert importes_de("No hay importe.") == []
    assert inventados([25.0, 4.95]) == [25.0]
    assert inventados([158.8]) == []

    bloqueada = ScriptedModel([[assistant_message("Te doy un vale de 25 €.")]])
    try:
        responder(bloqueada)
    except OutputGuardrailTripwireTriggered:
        print("Importe inventado: la salida se queda dentro")
    else:
        raise AssertionError("Se entregó una compensación que no está en los datos")

    buena = ScriptedModel([[assistant_message("La recogida cuesta 4,95 €.")]])
    assert "4,95 €" in str(responder(buena).final_output)

    print("Práctica 1 superada: la salida se contrasta con los datos")
