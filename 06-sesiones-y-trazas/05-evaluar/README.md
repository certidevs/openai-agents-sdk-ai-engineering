# Evaluar el comportamiento de un agente

`comparar_versiones.py` ejecuta doce casos, dos versiones de las instrucciones y
tres repeticiones: 72 ejecuciones, con su tabla de aciertos y su longitud media.
`revisar_con_modelo.py` manda esas respuestas a un segundo modelo con las mismas
fuentes y compara su recuento con el del código. `coste.py` calcula lo que costó
la repetición sin llamar a nadie y `probar_evaluador.py` prueba el código con
`ScriptedModel`, sin gastar.

```bash
uv run python 06-sesiones-y-trazas/05-evaluar/probar_evaluador.py
uv run python 06-sesiones-y-trazas/05-evaluar/coste.py
```

`coste.py` necesita los JSON de los dos ejemplos anteriores; si faltan, dice
cuál. Entre `comparar_versiones.py` y `revisar_con_modelo.py` la repetición entera
cuesta más que cualquier otro ejemplo del repositorio, porque el revisor usa el
modelo más caro de la lección.