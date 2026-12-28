"""Pruebas del esqueleto del módulo 1: configuración y aplicación.

No hacen ninguna llamada a la API: la configuración se prueba con diccionarios
de entorno y el agente, con un modelo simulado.
"""

import csv
from pathlib import Path

import pytest
from agents import RunConfig, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

import aplicacion
from aplicacion import crear_agente, responder
from configuracion import ConfiguracionFaltante, cargar_configuracion


def prueba_datos(tmp_path: Path) -> Path:
    """Escribe un CSV mínimo y devuelve su carpeta."""
    with (tmp_path / "pedidos.csv").open("w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=["pedido_id", "estado"])
        escritor.writeheader()
        escritor.writerow({"pedido_id": "56233", "estado": "En camino"})
    return tmp_path


def test_sin_clave_da_un_mensaje_claro():
    with pytest.raises(ConfiguracionFaltante, match="OPENAI_API_KEY"):
        cargar_configuracion(entorno={})


def test_servidor_local_desactiva_las_trazas():
    config = cargar_configuracion(
        entorno={
            "SERVIDOR_LOCAL_URL": "http://localhost:11434/v1",
            "SERVIDOR_LOCAL_MODELO": "qwen3.5:4b",
        }
    )
    assert config.servidor_local is True
    assert config.nombre_modelo == "qwen3.5:4b"
    assert config.ejecucion.tracing_disabled is True


def test_servidor_local_sin_modelo_falla():
    with pytest.raises(ConfiguracionFaltante, match="SERVIDOR_LOCAL_MODELO"):
        cargar_configuracion(entorno={"SERVIDOR_LOCAL_URL": "http://localhost:11434/v1"})


def test_con_clave_se_usa_el_modelo_por_defecto():
    config = cargar_configuracion(entorno={"OPENAI_API_KEY": "de-prueba"}, modelo_por_defecto="otro-modelo")
    assert config.servidor_local is False
    assert config.nombre_modelo == "otro-modelo"
    assert config.descripcion == "OpenAI (otro-modelo)"


def test_el_agente_solo_tiene_la_herramienta_de_lectura():
    modelo = ScriptedModel([[assistant_message("Pedido 56233: En camino.")]])
    agente = crear_agente(
        cargar_configuracion(entorno={"OPENAI_API_KEY": "de-prueba"}), modelo=modelo
    )
    resultado = responder(agente, "¿Dónde está el pedido 56233?", config_simulada())
    assert resultado.final_output == "Pedido 56233: En camino."
    assert [herramienta.name for herramienta in modelo.last_call.tools] == [
        "consultar_pedido"
    ]


def config_simulada() -> object:
    """Configuración de prueba: no llama a la API ni manda trazas."""
    from configuracion import Configuracion

    return Configuracion(
        modelo="simulado",
        servidor_local=False,
        nombre_modelo="simulado",
        ejecucion=RunConfig(tracing_disabled=True),
    )


def test_la_herramienta_lee_el_csv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(aplicacion, "RUTA_DATOS", prueba_datos(tmp_path))
    modelo = ScriptedModel(
        [
            [
                function_call(
                    "consultar_pedido",
                    {"pedido_id": "56233"},
                    call_id="consulta_1",
                )
            ],
            [assistant_message("Pedido 56233: En camino.")],
        ]
    )
    agente = crear_agente(config_simulada(), modelo=modelo)
    resultado = Runner.run_sync(
        agente, "¿Dónde está?", run_config=config_simulada().ejecucion
    )
    salidas = [
        elemento.output
        for elemento in resultado.new_items
        if type(elemento).__name__ == "ToolCallOutputItem"
    ]
    assert salidas == ["Pedido 56233: En camino."]