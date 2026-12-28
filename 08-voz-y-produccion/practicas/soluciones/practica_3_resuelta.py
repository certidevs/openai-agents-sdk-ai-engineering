"""Solución de la práctica 3 del módulo 8: el modelo no ve los datos de otra persona.

    uv run python 08-voz-y-produccion/practicas/soluciones/practica_3_resuelta.py
"""

import json
from typing import Any

from agents import Agent, RunConfig, Runner
from agents.run_config import CallModelData, ModelInputData
from agents.testing import ScriptedModel, assistant_message

CLIENTE = "Sofía García"
OTRO = "Alba López"
ENTRADA: list[Any] = [
    {"role": "user", "content": "Mi código es ALBA-7"},
    {"role": "assistant", "content": "Anotado, Alba López. ¿Qué necesitas?"},
    "¿Y mi pedido 56226?",
]


def texto_de(item: Any) -> str:
    """El texto de un elemento de la entrada, sea un string o un mensaje."""
    if isinstance(item, dict):
        contenido = item.get("content", item.get("text", ""))
        if isinstance(contenido, list):  # un mensaje con varias partes
            return " ".join(texto_de(parte) for parte in contenido)
        return str(contenido)
    if hasattr(item, "content"):
        return texto_de(item.content)
    return str(item)


def filtro_para(cliente: str):
    """Un filtro que quita los elementos que nombran a quien no consulta."""

    def filtro(datos: CallModelData) -> ModelInputData:
        entrada = datos.model_data
        limpios = [
            item
            for item in entrada.input
            if cliente in texto_de(item) or OTRO not in texto_de(item)
        ]
        return ModelInputData(input=limpios, instructions=entrada.instructions)

    return filtro


def configurar(cliente: str) -> RunConfig:
    """El RunConfig de una ejecución: sin trazas y sin los datos de otra persona."""
    return RunConfig(tracing_disabled=True, call_model_input_filter=filtro_para(cliente))


def ejecutar(modelo: ScriptedModel, cliente: str = CLIENTE):
    agente = Agent(name="Atencion", instructions="Contesta en dos frases.", model=modelo)
    return Runner.run_sync(agente, ENTRADA, run_config=configurar(cliente))


if __name__ == "__main__":
    assert texto_de("hola") == "hola"
    assert texto_de({"role": "user", "content": "Mi código es ALBA-7"}) == "Mi código es ALBA-7"
    assert texto_de({"role": "user", "content": [{"type": "input_text", "text": "hola"}]})

    modelo = ScriptedModel([[assistant_message("Tu pedido 56226 sale el lunes.")]])
    resultado = ejecutar(modelo)
    mandado = json.dumps(modelo.last_call.input, ensure_ascii=False, default=str)
    assert OTRO not in mandado, f"El modelo ha visto a otra persona: {mandado}"
    assert CLIENTE not in mandado
    assert "56226" in mandado, "se ha quedado también con lo que sí se necesita"

    # Sin filtro, esos datos viajan: la comparación que vale para el aviso.
    modelo_sin = ScriptedModel([[assistant_message("Vale.")]])
    agente = Agent(name="Atencion", instructions="Contesta en dos frases.", model=modelo_sin)
    Runner.run_sync(agente, ENTRADA, run_config=RunConfig(tracing_disabled=True))
    completo = json.dumps(modelo_sin.last_call.input, ensure_ascii=False, default=str)
    assert OTRO in completo

    print("Práctica 3 superada: lo que no es de quien consulta no llega al modelo")
