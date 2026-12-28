# Trazas: seguir cada paso de una ejecución

`arbol_de_tramos.py` ejecuta una consulta con traspaso y dos herramientas y
dibuja sus tramos con los tiempos; luego abre dos tramos y enseña que el
mensaje del cliente y los datos de los pedidos viajan en la traza.
`procesador_archivo.py` es esa pieza: el procesador, `dibujar()` y `datos_de()`.
`traza_sin_datos.py` repite la ejecución con `trace_include_sensitive_data=False`,
`vaciar_cola.py` muestra que sin `flush_traces()` la traza se queda en la cola y
`comprobar_trazas.py` verifica todo eso con `ScriptedModel`, sin gastar.

```bash
uv run python 06-sesiones-y-trazas/03-trazas/comprobar_trazas.py
uv run python 06-sesiones-y-trazas/03-trazas/arbol_de_tramos.py
```

Los tres primeros llaman a la API y son cortos. Los JSONL que escriben se dejan
fuera del repositorio con `.gitignore`: dentro hay datos de clientes.