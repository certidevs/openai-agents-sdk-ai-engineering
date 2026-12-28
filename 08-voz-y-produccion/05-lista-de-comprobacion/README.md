# Lista de comprobación antes de producción

`sistema.py` es el prototipo: una recepción con dos especialistas, una herramienta que escribe con
aprobación, sesiones y una respuesta de reserva. `atender.py` comprueba que contesta,
`prueba_sistema.py` lleva las pruebas del proyecto y `revisar.py` es la lista: siete comprobaciones
con modelos simulados y las trazas en memoria, que salen con error si falta alguna. Aquí
`sistema.py` ya trae los dos arreglos de la lección (una sesión por cliente y los datos del cliente
fuera de las trazas), así que los siete salen bien.

```bash
uv run python -m unittest discover -s 08-voz-y-produccion/05-lista-de-comprobacion -p "prueba*.py"
uv run python 08-voz-y-produccion/05-lista-de-comprobacion/revisar.py
```

`atender.py` sí llama a la API y deja la sesión en `sesiones.db`; `revisar.py` no gasta saldo.
