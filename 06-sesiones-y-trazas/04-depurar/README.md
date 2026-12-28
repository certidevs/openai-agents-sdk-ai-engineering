# Depurar un agente con sus trazas

`reproducir_fallo.py` provoca el fallo con la misma pregunta las veces que haga
falta: la herramienta busca el pedido siguiente y el modelo copia el dato
equivocado sin dar ningún error. `leer_traza.py` recorre la traza en orden y la
contrasta con el CSV. `medir_aciertos.py` mide si añadir "No te equivoques"
cambia algo (no) y qué pasa al arreglar solo el desfase. `probar_caso.py` fija el
caso como prueba con `ScriptedModel`, sin gastar.

```bash
uv run python 06-sesiones-y-trazas/04-depurar/probar_caso.py
uv run python 06-sesiones-y-trazas/04-depurar/reproducir_fallo.py
```

El resto llama a la API: dos veces `reproducir_fallo.py` y `leer_traza.py`, y
quince `medir_aciertos.py`. Los tres necesitan las trazas activadas, así que no
funcionan con un servidor local, que las desactiva.