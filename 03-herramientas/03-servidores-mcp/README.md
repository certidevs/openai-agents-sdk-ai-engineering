# Conectar servidores MCP

`servidor_pedidos.py` es un servidor MCP con seis herramientas, tres de ellas de escritura simulada. `agente_mcp.py` lo arranca con `MCPServerStdio` y le da sus herramientas al agente; `filtro_mcp.py` deja pasar solo dos de ellas y `aprobacion_mcp.py` pide aprobación antes de anular un pedido.

`dos_servidores.py` provoca el choque de nombres y lo arregla con `include_server_in_tool_names`. `servidor_roto.py` enseña el error cuando el servidor no arranca. `comprobar_mcp.py` hace todo el recorrido con `ScriptedModel`: arranca el servidor de verdad, pero no llama a la API.

```bash
uv run python 03-herramientas/03-servidores-mcp/comprobar_mcp.py
uv run python 03-herramientas/03-servidores-mcp/agente_mcp.py
```

Los ejemplos se ejecutan desde la carpeta del repositorio, así que el servidor se lanza con la ruta absoluta de su carpeta.