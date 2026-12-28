import asyncio
import json

import tienda
from agents import Agent, Runner
from agents.testing import ScriptedModel, assistant_message, function_call
from agents.tool_context import ToolContext
from tienda import (
    Cliente,
    consultar_existencias,
    consultar_pedido,
    consultar_politica,
    registrar_devolucion,
)


def llamar(herramienta, contexto, argumentos):
    entrada = json.dumps(argumentos)
    ctx = ToolContext(
        context=contexto,
        tool_name=herramienta.name,
        tool_call_id="t1",
        tool_arguments=entrada,
    )
    return asyncio.run(herramienta.on_invoke_tool(ctx, entrada))


def test_pedido_de_otro_cliente_no_se_revela():
    texto = llamar(consultar_pedido, Cliente("Irene Torres"),
                   {"pedido_id": "56128"})
    assert "Sofía" not in texto and "Entregado" not in texto
    assert "no está a nombre de este cliente" in texto


def test_pedido_propio_devuelve_estado():
    texto = llamar(consultar_pedido, Cliente("Sofía Marín"),
                   {"pedido_id": "56128"})
    assert texto.startswith("Pedido 56128: Entregado")


def test_existencias_por_nombre_y_talla():
    zapatillas = llamar(consultar_existencias, Cliente("x"),
                        {"producto": "Zapatillas Ordesa", "talla": "42"})
    botas = llamar(consultar_existencias, Cliente("x"),
                   {"producto": "Botas de nieve Aísa", "talla": "39"})
    assert "0 unidades" in zapatillas
    assert "8 unidades" in botas


def test_politica_rechaza_ruta_fuera_de_la_lista():
    texto = llamar(consultar_politica, Cliente("x"),
                   {"tema": "../../etc/passwd"})
    assert texto == "No hay normas sobre ../../etc/passwd."


def test_registro_solo_para_pedido_propio(tmp_path, monkeypatch):
    registro = tmp_path / "devoluciones.jsonl"
    monkeypatch.setattr(tienda, "REGISTRO", registro)
    llamar(registrar_devolucion, Cliente("Irene Torres"),
           {"pedido_id": "56128", "motivo": "no quiere"})
    assert not registro.exists()
    texto = llamar(registrar_devolucion, Cliente("Julia Romero"),
                   {"pedido_id": "56077", "motivo": "color"})
    assert texto.startswith("Solicitud de devolución del pedido 56077 registrada")
    lineas = registro.read_text(encoding="utf-8").splitlines()
    assert len(lineas) == 1
    assert json.loads(lineas[0])["pedido_id"] == "56077"


def test_agente_con_modelo_de_guion_llama_a_la_herramienta():
    modelo = ScriptedModel([
        [function_call("consultar_pedido", {"pedido_id": "56128"},
                       call_id="c1")],
        [assistant_message("Tu pedido 56128 está entregado.")],
    ])
    agente = Agent(name="Devoluciones", instructions="Responde en español.",
                   model=modelo, tools=[consultar_pedido])
    resultado = Runner.run_sync(agente, "¿Dónde está el pedido 56128?",
                                context=Cliente("Sofía Marín"))
    llamada = next(i for i in resultado.new_items
                   if type(i).__name__ == "ToolCallItem")
    assert "56128" in llamada.raw_item.arguments
    assert resultado.final_output == "Tu pedido 56128 está entregado."
    modelo.assert_complete()
