# Pausar una ejecución para pedir aprobación

`sistema_devoluciones.py` marca `registrar_devolucion` con `needs_approval=True`: la ejecución se para antes de registrar nada. `pedir_aprobacion.py` lanza la solicitud y contrasta el importe con el CSV y las políticas, y `reanudar_aprobacion.py` recupera esa pausa en `pausa.txt` para aprobar o rechazar con motivo.

`umbral_aprobacion.py` pide revisión solo a partir de 100 € y `comprobar_aprobacion.py` prueba las dos rutas con `ScriptedModel`, sin gastar.

```bash
uv run python 05-barreras/04-aprobacion-humana/comprobar_aprobacion.py
uv run python 05-barreras/04-aprobacion-humana/pedir_aprobacion.py
uv run python 05-barreras/04-aprobacion-humana/reanudar_aprobacion.py aprobar
```

`pedir_aprobacion.py` deja `pausa.txt` en la carpeta del repositorio. Sin ese fichero, `reanudar_aprobacion.py` no tiene nada que reanudar.