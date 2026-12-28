# Conversaciones largas: resumir en vez de olvidar

El historial de `datos/chat_largo.json` guarda al principio las tallas que
usa una clienta y su hija. `conversaciones_largas.ipynb` mide lo que cuesta
enviarlo todo, comprueba qué pierde `SessionSettings(limit=6)` y compacta
con `OpenAIResponsesCompactionSession` y con `context_management` en el
servidor. `comprobar_conversaciones.py` fija sin gastar que el historial
completo incluye las tallas y que con `limit=6` no llegan al modelo, y
`ajustes.py` es la copia que usa el cuaderno para elegir el modelo.

```bash
uv run python 06-sesiones-y-trazas/02-conversaciones-largas/comprobar_conversaciones.py
```

`comprobar_conversaciones.py` no llama a la API. El cuaderno sí la llama y
necesita los datos descargados con `uv run python datos/descargar.py`.
