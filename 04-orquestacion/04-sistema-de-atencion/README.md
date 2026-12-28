# Un sistema de atención con tres agentes

`sistema.py` tiene el sistema entero: `Pedidos`, `Devoluciones` y `Recepcion`, cada una con sus herramientas, y `Atencion`, un agente único con todas las herramientas para comparar. Los siete ficheros de la lección usan esas piezas.

`comparar_40.py` pasa los cuarenta mensajes por los dos diseños, tres vueltas cada uno, y dice dónde gana cada uno. `comparar_casos.py` hace lo mismo con los casos que traen varias fuentes. `traza_local.py` guarda la traza en un JSON tuyo y `comprobar_sistema.py` verifica las dos rutas con `ScriptedModel`.

```bash
uv run python 04-orquestacion/04-sistema-de-atencion/comprobar_sistema.py
uv run python 04-orquestacion/04-sistema-de-atencion/traza_local.py
```

`comparar_40.py` y `comparar_casos.py` hacen cientos de llamadas: son los ejemplos que más llamadas hacen del repositorio, unos 4 céntimos por ejecución.