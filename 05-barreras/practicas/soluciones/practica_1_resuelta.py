"""Solución de la práctica 1: una barrera de salida sin importes inventados.

Ejecuta las mismas comprobaciones que `practica_1.py`, con las funciones hechas.

    uv run python 05-barreras/practicas/soluciones/practica_1_resuelta.py
"""

import sys
from pathlib import Path

from agents import GuardrailFunctionOutput
from agents.testing import ScriptedModel, assistant_message

# La práctica y la solución comparten los datos, la barrera y el montaje.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import practica_1  # noqa: E402
from practica_1 import PERMITIDOS, RE_IMPORTE, responder  # noqa: E402


def importes_de(texto: str) -> list[float]:
    cifras = RE_IMPORTE.findall(texto)
    return [round(float(cifra.replace(",", ".")), 2) for cifra in cifras]


def inventados(importes: list[float]) -> list[float]:
    return [importe for importe in importes if importe not in PERMITIDOS]


def barrera(ctx: object, agente: object, salida: object) -> GuardrailFunctionOutput:
    hallados = importes_de(str(salida))
    raros = inventados(hallados)
    return GuardrailFunctionOutput(
        output_info={"hallados": hallados, "inventados": raros},
        tripwire_triggered=bool(raros),
    )


# El montaje de la práctica llama a su propia barrera: aquí se cambia la suya.
practica_1.barrera = barrera


if __name__ == "__main__":
    from agents.exceptions import OutputGuardrailTripwireTriggered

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

    print("Práctica 1 resuelta: la salida se contrasta con los datos")