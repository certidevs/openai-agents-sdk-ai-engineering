"""Práctica 2: un aviso cuando la herramienta falla.

La herramienta del transporte se cae. Sin un aviso propio, el modelo solo recibe
una línea genérica que no dice nada: no puede explicarle nada al cliente. Con un
aviso escrito por ti, sí. Escribe ese aviso y compara los dos casos.

1. `aviso(contexto, error)`: devuelve el texto que verá el modelo cuando la
   herramienta falle. Tiene que admitir los dos argumentos, el contexto y el
   error, porque así lo llama el SDK. No puede llevar la dirección interna del
   sistema ni el tipo del error: eso es de tu registro, no del modelo.
2. `crear_agente(modelo, con_aviso=True)`: un `Agent` con nombre "Devoluciones"
   y la herramienta `consultar_transportista`. Con `con_aviso=True` se monta con
   `function_tool(consultar_transportista, failure_error_function=aviso)`; con
   `False`, sin aviso propio, para comparar.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 03-herramientas/practicas/practica_2.py

Las comprobaciones usan un modelo simulado y no gastan saldo. Miran qué recibe el
modelo en los dos casos. La solución está en
`soluciones/practica_2_resuelta.py`.
"""

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

PREGUNTA = "¿Qué empresa de transporte lleva el pedido 56128?"
RESPUESTA = "El sistema de transporte no responde ahora mismo."
ARGUMENTOS = {"pedido_id": "56128"}


def consultar_transportista(pedido_id: str) -> str:
    """Devuelve la empresa de transporte de un pedido. Falla a propósito."""
    raise ConnectionError("sin conexión con 10.0.0.7:8080")


def aviso(contexto: object, error: Exception) -> str:
    """El texto que recibe el modelo cuando la herramienta falla."""
    raise NotImplementedError("Falta escribir aviso().")


def crear_agente(modelo: object, con_aviso: bool = True) -> Agent:
    """El agente con la herramienta del transporte, con o sin aviso propio."""
    raise NotImplementedError("Falta escribir crear_agente().")


def salida_de_la_herramienta(modelo: ScriptedModel, con_aviso: bool) -> str:
    """Ejecuta y devuelve lo que la herramienta dejó al modelo. Ya está hecho."""
    resultado = Runner.run_sync(
        crear_agente(modelo, con_aviso=con_aviso),
        PREGUNTA,
        run_config=RunConfig(tracing_disabled=True),
    )
    assert resultado.final_output == RESPUESTA
    for elemento in resultado.new_items:
        if type(elemento).__name__ == "ToolCallOutputItem":
            return str(elemento.output)
    raise AssertionError("La herramienta no llegó a ejecutarse")


if __name__ == "__main__":
    guion = lambda: ScriptedModel(
        [
            [
                function_call(
                    "consultar_transportista", ARGUMENTOS, call_id="c1"
                )
            ],
            [assistant_message(RESPUESTA)],
        ]
    )

    propio = aviso(None, ConnectionError("prueba")).strip()
    con_aviso = salida_de_la_herramienta(guion(), con_aviso=True).strip()
    assert con_aviso == propio, "El modelo recibe exactamente tu aviso"
    assert "10.0.0.7" not in con_aviso, (
        "El aviso no puede llevar la dirección interna del sistema"
    )
    assert "ConnectionError" not in con_aviso, "Ni el tipo del error"

    sin_aviso = salida_de_la_herramienta(guion(), con_aviso=False).strip()
    assert sin_aviso != propio, (
        "Sin aviso propio no llega tu texto: llega una línea genérica"
    )
    assert "error" in sin_aviso.lower(), "Y no dice qué se puede hacer"

    print("Práctica 2 superada: el modelo recibe un aviso, no una línea genérica")
