# Respuesta en flujo y eventos

`flujo.py` ejecuta la misma pregunta sin flujo y con flujo, tres veces, y compara el tiempo hasta el primer texto. Recorre las tres familias de eventos y muestra lo que va llegando. `cancelar_flujo.py` corta la ejecución a los 120 caracteres y conserva el texto que ya llegó.

`comprobar_flujo.py` repite el recorrido con `ScriptedModel`: se puede ejecutar sin gastar y enseña a contar las familias de eventos.

```bash
uv run python 02-agentes/04-respuesta-en-flujo/comprobar_flujo.py
uv run python 02-agentes/04-respuesta-en-flujo/flujo.py
```