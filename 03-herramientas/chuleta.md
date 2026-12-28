# Chuleta de herramientas

## Una herramienta tuya

| Cosa | Cómo se escribe |
|---|---|
| Desde una función | `@function_tool` encima de la función |
| Con contexto | El primer parámetro es `ctx: RunContextWrapper[TuContexto]` |
| Cambiar el nombre | `@function_tool(name_override="consultar_pedido")` |
| Cambiar la descripción | `function_tool(cuerpo, description_override="...")` |
| Aviso cuando falla | `function_tool(cuerpo, failure_error_function=aviso)` |
| Activarla según el caso | `function_tool(cuerpo, is_enabled=lambda ctx, agente: ...)` |
| Cargarla tarde | `function_tool(cuerpo, defer_loading=True)` |

Lo que ve el modelo se puede imprimir: `herramienta.name`,
`herramienta.description` y `herramienta.params_json_schema`. El docstring es la
descripción, y los `Args:` son la ayuda de cada parámetro.

## Herramientas alojadas

| Cosa | Cómo se escribe |
|---|---|
| Búsqueda web | `WebSearchTool(filters={"allowed_domains": ["boe.es"]})` |
| Buscar en ficheros | `FileSearchTool(vector_store_ids=[id], max_num_results=3)` |
| Ejecutar código | `CodeInterpreterTool(tool_config={...})` con los `file_ids` |
| Descargas en diferido | `ToolSearchTool()` junto a las herramientas con `defer_loading=True` |

## Servidores MCP

| Cosa | Cómo se escribe |
|---|---|
| Un servidor por proceso | `MCPServerStdio(name=..., params={"command": ..., "args": [...]})` |
| Usarlo en el agente | `Agent(..., mcp_servers=[servidor])` |
| Abrirlo y cerrarlo | `async with servidor:` |
| Sus herramientas | `await servidor.list_tools()` |
| Dejar pasar algunas | `create_static_tool_filter(allowed_tool_names=[...])` y `tool_filter=` |
| Pedir aprobación | `require_approval=lambda run_context, agent, tool: ...` |
| Nombres sin choques | `Agent(..., mcp_config={"include_server_in_tool_names": True})` |
| Escribir un servidor | `MCPServer("nombre")` y `@servidor.tool()` sobre cada función |

Un servidor MCP es un proceso aparte: si no arranca, la excepción salta al
abrirlo, no al llamarlo.

## Errores y filtros

| Caso | Qué pasa |
|---|---|
| La herramienta lanza una excepción | El error se cuenta al modelo y la ejecución sigue |
| Con `failure_error_function` | El modelo recibe tu aviso en vez del error |
| Con `failure_error_function=None` | La ejecución para y salta `UserError` |
| El modelo pide una herramienta que no existe | Depende de `tool_not_found_behavior` |
| Llamada sin aprobación | El resultado trae la llamada en `interruptions` |

## Comprobar una herramienta a mano

```python
import asyncio, json
from agents.tool_context import ToolContext


def llamar(herramienta, contexto, argumentos):
    entrada = json.dumps(argumentos)
    ctx = ToolContext(
        context=contexto,
        tool_name=herramienta.name,
        tool_call_id="t1",
        tool_arguments=entrada,
    )
    return asyncio.run(herramienta.on_invoke_tool(ctx, entrada))
```

Así se prueba la herramienta sola, sin modelo y sin red.