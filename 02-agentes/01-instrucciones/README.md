# Instrucciones y contexto de ejecución

`instrucciones.py` monta el agente con un contexto tipado: las instrucciones se construyen con una función que recibe el contexto, así entran el nombre de la persona y el día, y no entra su correo. La herramienta lee el estado del pedido desde el contexto.

`comprobar_contexto.py` usa `ScriptedModel` para ver qué llega de verdad al modelo: el nombre sí, el correo solo si lo escribes tú a mano. `medir_contexto.py` mide cuántos tokens añade cada línea que metes en las instrucciones.

```bash
uv run python 02-agentes/01-instrucciones/comprobar_contexto.py
```