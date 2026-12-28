"""Práctica 3: que el modelo no vea los datos de otra persona.

El historial que llega a una ejecución no siempre es limpio: una sesión mal
identificada, un mensaje reenviado o un ejemplo copiado de otra conversación traen
el nombre de quien no consulta. La lección lo comprueba mirando las trazas; aquí se
impide que esos elementos salgan del programa, con un `call_model_input_filter`.

El cliente que consulta es `CLIENTE` y el que no, `OTRO`. `ENTRADA` es lo que llega
a la ejecución: dos mensajes de otra conversación y la pregunta de ahora.

Te faltan tres piezas:

1. `texto_de(item)`: el texto de un elemento de la entrada. Puede ser un string, un
   mensaje con `content`, un mensaje con varias partes y una lista dentro de
   `content`. Sirve para poder buscar un nombre dentro de cualquiera.
2. `filtro_para(cliente)`: devuelve un filtro. Ese filtro recibe los `CallModelData`
   y devuelve un `ModelInputData` con la entrada sin los elementos que nombran a
   otra persona; las instrucciones se pasan tal cual.
3. `configurar(cliente)`: un `RunConfig` con `tracing_disabled=True` y ese filtro.

Rellena donde pone `raise NotImplementedError` y ejecuta, desde la carpeta del
repositorio:

    uv run python 07-voz-y-produccion/practicas/practica_3.py

No llama a la API: el modelo es un `ScriptedModel` con respuestas escritas a mano.
La solución está en `soluciones/practica_3_resuelta.py`.
"""

import json
from typing import Any

from agents import Agent, RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message

CLIENTE = "Sofía García"
OTRO = "Alba López"
ENTRADA: list[Any] = [
    {"role": "user", "content": "Mi código es ALBA-7"},
    {"role": "assistant", "content": "Anotado, Alba López. ¿Qué necesitas?"},
    "¿Y mi pedido 56226?",
]


def texto_de(item: Any) -> str:
    """El texto de un elemento de la entrada."""
    raise NotImplementedError("Falta escribir texto_de().")


def filtro_para(cliente: str):
    """Devuelve un filtro que quita los elementos de otra persona."""
    raise NotImplementedError("Falta escribir filtro_para().")


def configurar(cliente: str) -> RunConfig:
    """El RunConfig de una ejecución: sin trazas y sin los datos de otra persona."""
    raise NotImplementedError("Falta escribir configurar().")


def ejecutar(modelo: ScriptedModel, cliente: str = CLIENTE):
    """Ejecuta con el filtro puesto. Ya está hecho."""
    agente = Agent(name="Atencion", instructions="Contesta en dos frases.", model=modelo)
    return Runner.run_sync(agente, ENTRADA, run_config=configurar(cliente))


if __name__ == "__main__":
    assert texto_de("hola") == "hola"
    assert texto_de({"role": "user", "content": "Mi código es ALBA-7"}) == "Mi código es ALBA-7"
    assert texto_de({"role": "user", "content": [{"type": "input_text", "text": "hola"}]})

    modelo = ScriptedModel([[assistant_message("Tu pedido 56226 sale el lunes.")]])
    ejecutar(modelo)
    mandado = json.dumps(modelo.last_call.input, ensure_ascii=False, default=str)
    assert OTRO not in mandado, f"El modelo ha visto a otra persona: {mandado}"
    assert CLIENTE not in mandado
    assert "56226" in mandado, "se ha quedado también con lo que sí se necesita"

    # Sin filtro, esos datos viajan: la comparación que hace que el filtro valga.
    modelo_sin = ScriptedModel([[assistant_message("Vale.")]])
    agente = Agent(name="Atencion", instructions="Contesta en dos frases.", model=modelo_sin)
    Runner.run_sync(agente, ENTRADA, run_config=RunConfig(tracing_disabled=True))
    completo = json.dumps(modelo_sin.last_call.input, ensure_ascii=False, default=str)
    assert OTRO in completo

    print("Práctica 3 superada: lo que no es de quien consulta no llega al modelo")
