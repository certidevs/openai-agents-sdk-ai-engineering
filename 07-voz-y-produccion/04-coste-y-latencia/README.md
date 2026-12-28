# Coste, latencia y límites

`registro.py` suma el uso de cada ejecución y lo apunta a `uso.jsonl` con sus dólares, y
`costes.py` compara cinco casos sobre la misma pregunta: pregunta suelta, conversación cara,
herramienta justa, historial recortado y razonar poco. `espia.py` mira lo que se manda justo antes
de salir y `cache.py` mide los tokens leídos y escritos en la caché en cuatro combinaciones.
`presupuesto.py` corta antes de pagar con un `RunHooks.on_llm_start`, y `prueba_presupuesto.py` lo
comprueba con un modelo simulado.

```bash
uv run python 07-voz-y-produccion/04-coste-y-latencia/prueba_presupuesto.py
uv run python 07-voz-y-produccion/04-coste-y-latencia/costes.py
```

Todos menos la prueba llaman a la API y son los que más gastan del módulo: `costes.py` hace diez
llamadas y `cache.py`, ocho. Cada ejecución deja su línea en `uso.jsonl`.
