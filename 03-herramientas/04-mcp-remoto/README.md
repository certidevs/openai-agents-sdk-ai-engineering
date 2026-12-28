# MCP remoto: tu programa o OpenAI llaman al servidor

Conecta el servidor MCP público de DeepWiki por los dos caminos del SDK.
`listar_deepwiki.py` muestra sus herramientas sin llamar a ningún modelo.
`cliente_deepwiki.py` lo conecta con un agente desde tu programa con
`MCPServerStreamableHttp` y `alojado_deepwiki.py` usa `HostedMCPTool`, donde
llama OpenAI. `gestor_servidores.py` aísla un servidor caído con
`MCPServerManager` y `comprobar_remoto.py` fija, sin gastar, que los
reintentos valen 0 por defecto y que solo se aprueban las herramientas de
solo lectura.

```bash
uv run python 03-herramientas/04-mcp-remoto/comprobar_remoto.py
uv run python 03-herramientas/04-mcp-remoto/listar_deepwiki.py
uv run python 03-herramientas/04-mcp-remoto/cliente_deepwiki.py
```

`listar_deepwiki.py` y `gestor_servidores.py` no llaman a la API de OpenAI,
pero sí al servidor remoto. `cliente_deepwiki.py` y `alojado_deepwiki.py`
llaman a la API y necesitan una clave con saldo.
