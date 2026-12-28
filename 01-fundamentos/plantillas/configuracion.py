"""Configuración de una aplicación de agentes.

Lévalo a tu proyecto: aquí se decide una sola vez con qué modelo se ejecuta la
aplicación, si las trazas se envían a OpenAI o se desactivan, y con qué
`RunConfig` se ejecuta. El resto del programa pide la configuración y no vuelve
a mirar variables de entorno.

    from configuracion import cargar_configuracion

    config = cargar_configuracion()
    agente = Agent(name="Atención", instructions=..., model=config.modelo)

Pruebas de esta pieza en `tests/test_esqueleto.py`.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping

from agents import (
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    RunConfig,
    set_tracing_disabled,
)
from dotenv import load_dotenv

MODELO_POR_DEFECTO = "gpt-6-luna"


class ConfiguracionFaltante(RuntimeError):
    """Falta algo del entorno para poder ejecutar."""


@dataclass(frozen=True)
class Configuracion:
    modelo: object
    servidor_local: bool
    nombre_modelo: str
    ejecucion: RunConfig

    @property
    def descripcion(self) -> str:
        destino = "servidor local" if self.servidor_local else "OpenAI"
        return f"{destino} ({self.nombre_modelo})"


def cargar_configuracion(
    entorno: Mapping[str, str] | None = None,
    modelo_por_defecto: str = MODELO_POR_DEFECTO,
    cargar_env: bool = True,
) -> Configuracion:
    """Devuelve la configuración a partir del entorno.

    `entorno` permite pasar otro diccionario, útil en las pruebas: así no hacen
    falta variables de entorno de verdad.
    """
    if entorno is None:
        if cargar_env:
            load_dotenv()
        entorno = os.environ

    url = entorno.get("SERVIDOR_LOCAL_URL")
    if url:
        modelo_local = entorno.get("SERVIDOR_LOCAL_MODELO")
        if not modelo_local:
            raise ConfiguracionFaltante(
                "Falta SERVIDOR_LOCAL_MODELO en el entorno."
            )
        set_tracing_disabled(True)
        cliente = AsyncOpenAI(base_url=url, api_key="local")
        return Configuracion(
            modelo=OpenAIChatCompletionsModel(
                model=modelo_local, openai_client=cliente
            ),
            servidor_local=True,
            nombre_modelo=modelo_local,
            ejecucion=RunConfig(tracing_disabled=True),
        )

    if not entorno.get("OPENAI_API_KEY"):
        raise ConfiguracionFaltante(
            "Falta OPENAI_API_KEY. Copia .env.example a .env y pon tu clave, "
            "o define SERVIDOR_LOCAL_URL para usar un servidor local."
        )
    return Configuracion(
        modelo=modelo_por_defecto,
        servidor_local=False,
        nombre_modelo=modelo_por_defecto,
        ejecucion=RunConfig(tracing_disabled=False),
    )