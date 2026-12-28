# Traspasos entre agentes

`traspaso_real.py` pone a `Recepcion` a derivar a `Devoluciones` con un motivo validado por un modelo de Pydantic, y encadena dos turnos sobre la misma sesión. `comparar_filtro.py` mide cuántos tokens ahorra un `input_filter` que recorta el historial que se pasa al especialista.

`ciclo_traspasos.py` provoca dos agentes que se derivan el uno al otro y muestra cómo corta `max_turns`. `comprobar_traspaso.py` verifica la ruta con `ScriptedModel`, sin gastar.

```bash
uv run python 04-orquestacion/01-traspasos/comprobar_traspaso.py
uv run python 04-orquestacion/01-traspasos/traspaso_real.py
```

`traspaso_real.py` deja la sesión en `sesiones.sqlite3`, en la carpeta del repositorio.