# Qué es el OpenAI Agents SDK y qué piezas tiene

`api_manual.py` escribe el bucle a mano con la Responses API y `agente_sdk.py` hace lo mismo con el SDK, con `Agent`, `@tool` y `Runner.run_sync`. Los dos consultan el estado de un pedido con `datos_tienda.py` y `contar_lineas.py` compara cuánto código hay en cada uno.

`clasificar.py` es una llamada sencilla, sin herramientas, y `comprobar_agente_sdk.py` revisa el montaje con `ScriptedModel`: no hace llamadas de red, así que no gasta saldo.

```bash
uv run python 01-fundamentos/01-introduccion/agente_sdk.py
uv run python 01-fundamentos/01-introduccion/comprobar_agente_sdk.py
```