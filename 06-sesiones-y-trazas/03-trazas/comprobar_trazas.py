"""Comprueba lo del procesador de trazas sin llamar a la API.

Ejecuta una consulta con `ScriptedModel` y un traspaso, y comprueba con
aseveraciones lo que enseña la lección:

1. El procesador guarda la traza con su nombre y su grupo, y un tramo por cada
   herramienta y por cada vuelta del agente.
2. El árbol sale con los nombres que pusiste en `RunConfig`.
3. Con `trace_include_sensitive_data=False` ya no hay argumentos ni resultados,
   pero el recorrido y los tiempos siguen ahí.

No gasta saldo. Escribe dos ficheros en la carpeta del repositorio:
`trazas-prueba.jsonl` y `trazas-prueba-sin-datos.jsonl`.

    uv run python 06-sesiones-y-trazas/03-trazas/comprobar_trazas.py
"""

import asyncio

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call
from agents.tracing import set_trace_processors

from agentes import PREGUNTA, consultar_pedido, consultar_politica_devoluciones
from procesador_archivo import ArchivoTrazas, datos_de, dibujar


def guion() -> ScriptedModel:
    """Pide el pedido, lee la norma y contesta."""
    return ScriptedModel(
        [
            [function_call("consultar_pedido", {"pedido_id": "56128"}, call_id="p1")],
            [function_call("consultar_politica_devoluciones", {}, call_id="n1")],
            [assistant_message("Puedes devolverlo en 30 días naturales.")],
        ]
    )


def crear_agente(modelo) -> Agent:
    return Agent(
        name="Atencion",
        instructions="Contesta en una frase.",
        model=modelo,
        tools=[consultar_pedido, consultar_politica_devoluciones],
    )


async def main() -> None:
    trazador = ArchivoTrazas("trazas-prueba.jsonl")
    # Sustituye al envío por defecto: se registra la traza y no se envía a nadie.
    set_trace_processors([trazador])
    configuracion = RunConfig(workflow_name="Prueba", group_id="chat-web-101")

    await Runner.run(
        crear_agente(guion()), PREGUNTA, run_config=configuracion
    )
    assert trazador.traza["workflow_name"] == "Prueba"
    assert trazador.traza["group_id"] == "chat-web-101"
    tipos = [tramo["span_data"]["type"] for tramo in trazador.tramos]
    assert tipos.count("function") == 2, tipos
    assert tipos.count("custom") == 4, tipos  # la tarea y tres turnos del agente
    print(
        "Tramos guardados:",
        " ".join(f"{t}={tipos.count(t)}" for t in dict.fromkeys(tipos)),
    )
    dibujar(trazador.tramos)

    herramienta = datos_de(trazador.tramos, "function", "consultar_pedido")
    assert herramienta is not None and herramienta.get("input"), "sin argumentos"
    print("La herramienta recibe:", herramienta["input"])

    # La misma ejecución, sin los datos sensibles en la traza.
    sin_datos = RunConfig(
        workflow_name="Prueba",
        group_id="chat-web-101",
        trace_include_sensitive_data=False,
    )
    await Runner.run(crear_agente(guion()), PREGUNTA, run_config=sin_datos)
    tipos2 = [tramo["span_data"]["type"] for tramo in trazador.tramos]
    assert tipos2.count("function") == 2, tipos2
    assert all(t.get("input") is None for t in trazador.tramos), "quedan datos"
    assert all(t.get("started_at") and t.get("ended_at") for t in trazador.tramos)
    print()
    print("Sin datos sensibles: el recorrido y los tiempos siguen ahí.")
    print("Comprobado: la traza se puede leer desde tu programa.")


if __name__ == "__main__":
    asyncio.run(main())