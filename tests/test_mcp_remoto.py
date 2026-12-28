"""Pruebas de la aprobación de llamadas MCP alojadas.

Al cargar `comprobar_remoto` se ejecutan sus comprobaciones sin red: los
reintentos valen 0 y un `ScriptedModel` contesta al agente. Aquí se
comprueba además qué decide `aprobar_llamada` para cada herramienta.
"""

import pytest

from agents import MCPToolApprovalRequest
from agents.mcp import MCPServerStreamableHttp
from openai.types.responses.response_output_item import McpApprovalRequest

from cargar_leccion import cargar

remoto = cargar(
    "mcp_remoto_comprobar", "03-herramientas/04-mcp-remoto/comprobar_remoto.py"
)


def test_los_reintentos_valen_cero_por_defecto():
    servidor = MCPServerStreamableHttp(
        name="DeepWiki",
        params={"url": "https://mcp.deepwiki.com/mcp", "timeout": 15},
    )
    assert servidor.max_retry_attempts == 0


@pytest.mark.parametrize(
    "nombre,aprobada", [("ask_wiki_question", True), ("borrar_repositorio", False)]
)
def test_solo_se_aprueban_las_herramientas_de_solo_lectura(nombre, aprobada):
    dato = McpApprovalRequest(
        id="req_1",
        type="mcp_approval_request",
        server_label="deepwiki",
        name=nombre,
        arguments="{}",
    )
    decision = remoto.aprobar_llamada(
        MCPToolApprovalRequest(ctx_wrapper=None, data=dato)
    )
    assert decision["approve"] is aprobada
