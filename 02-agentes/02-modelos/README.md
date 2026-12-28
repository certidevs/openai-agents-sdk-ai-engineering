# Modelos y ajustes

`seleccionar_modelo.py` muestra las tres prioridades: la del modelo por defecto, la del agente y la de `RunConfig`. `comparar_modelos.py` pasa los cuarenta mensajes por tres modelos y compara aciertos, céntimos y segundos; al final comprueba con `ScriptedModel` que la salida se valida sin gastar. `ajustar_modelos.py` ajusta esfuerzo, tiempo límite y reintentos para dos tareas distintas.

`ver_traza_local.py` guarda la traza en un JSONL tuyo y la lee sin abrir el panel. Los cuatro llaman a la API: son ejemplos de medición, y cada pasada cuesta céntimos.

```bash
uv run python 02-agentes/02-modelos/seleccionar_modelo.py
```