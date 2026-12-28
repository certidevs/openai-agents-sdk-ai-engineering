# Patrones de orquestación: quién decide el siguiente paso

`comparar_patrones.py` pasa los mismos veinte casos por tres diseños: traspasos, agentes como herramientas y un `if` en código. Compara rutas acertadas, segundos, tokens y dólares, con tres tandas y medianas.

`paralelo_y_revision.py` ejecuta dos tareas independientes a la vez y después pasa un borrador por un revisor con salida estructurada, con un máximo de rondas. `comprobar_ruta.py` verifica la ruta de un traspaso con `ScriptedModel`, sin gastar.

```bash
uv run python 04-orquestacion/03-patrones/comprobar_ruta.py
uv run python 04-orquestacion/03-patrones/comparar_patrones.py
```

`comparar_patrones.py` es el ejemplo con más llamadas del repositorio: unas 180 por ejecución, aunque salga por menos de medio céntimo. Ejecútalo si vas a medir de verdad.