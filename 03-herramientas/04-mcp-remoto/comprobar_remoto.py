from agents import (
    Agent,
    HostedMCPTool,
    MCPToolApprovalFunctionResult,
    MCPToolApprovalRequest,
    Runner,
    set_tracing_disabled,
)
from agents.mcp import MCPServerStreamableHttp
from agents.testing import ScriptedModel, assistant_message
from openai.types.responses.response_output_item import McpApprovalRequest

set_tracing_disabled(True)
HERRAMIENTAS_SEGURAS = {"read_wiki_structure", "ask_wiki_question"}


def aprobar_llamada(
    peticion: MCPToolApprovalRequest,
) -> MCPToolApprovalFunctionResult:
    if peticion.data.name in HERRAMIENTAS_SEGURAS:
        return {"approve": True}
    return {"approve": False, "reason": "Requiere revisión humana"}


servidor = MCPServerStreamableHttp(
    name="DeepWiki",
    params={"url": "https://mcp.deepwiki.com/mcp", "timeout": 15},
)
assert servidor.max_retry_attempts == 0
print("Reintentos por defecto:", servidor.max_retry_attempts)

for nombre in ("ask_wiki_question", "borrar_repositorio"):
    dato = McpApprovalRequest(
        id="req_1",
        type="mcp_approval_request",
        server_label="deepwiki",
        name=nombre,
        arguments="{}",
    )
    decision = aprobar_llamada(MCPToolApprovalRequest(ctx_wrapper=None, data=dato))
    print(f"{nombre}: {decision}")

modelo = ScriptedModel([[assistant_message("Revisión lista.")]])
herramienta = HostedMCPTool(
    tool_config={
        "type": "mcp",
        "server_label": "deepwiki",
        "server_url": "https://mcp.deepwiki.com/mcp",
        "require_approval": "always",
    },
    on_approval_request=aprobar_llamada,
)
agente = Agent(name="Devoluciones", model=modelo, tools=[herramienta])
resultado = Runner.run_sync(agente, "Comprueba la configuración.")
assert resultado.final_output == "Revisión lista."
modelo.assert_complete()
print("Agente comprobado:", resultado.final_output)
