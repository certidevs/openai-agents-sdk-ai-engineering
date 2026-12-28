# Plantillas del módulo 3

[`auditoria.py`](auditoria.py): el registro de lo que hacen las herramientas.
`envolver` devuelve la misma función con un apuntamiento al lado: qué se pidió,
cuánto tardó y si salió bien o lanzó un error. Conserva el docstring y la firma,
así que la función envuelta sigue sirviendo para `@function_tool`. `resumen()`
cuenta las llamadas por herramienta y avisa de los fallos, y `guardar()` deja el
registro en un JSONL.

```bash
uv run python 03-herramientas/plantillas/auditoria.py
```

Envuelve solo lo que escribe o lo que cuesta:

```python
from auditoria import Registro

registro = Registro(Path("registro_herramientas.jsonl"))
registrar_devolucion = registro.envolver(registrar_devolucion)
```

Con `envolver` no cambies el comportamiento: si la función falla, la excepción
sigue subiendo. El registro es para saber qué pasó, no para taparlo.