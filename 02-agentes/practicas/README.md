# Prácticas del módulo 2

Dos prácticas nuevas sobre la salida de los agentes. Las dos usan un modelo
simulado, así que no gastan saldo y se pueden ejecutar las veces que haga falta.

| Práctica | Qué resuelve |
|---|---|
| `practica_1.py` | Una salida estructurada que la aplicación puede usar |
| `practica_2.py` | Un lote de clasificaciones y su control de calidad |

El enunciado está al principio de cada fichero y las comprobaciones, al final.
Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde la
carpeta del repositorio:

```bash
uv run python 02-agentes/practicas/practica_1.py
uv run python 02-agentes/practicas/practica_2.py
```

En la primera, la última comprobación es la que importa: una salida a la que
falta un campo tiene que rechazar la ejecución, no colarse en tu aplicación.
Mientras queden funciones sin resolver, el script para con un
`NotImplementedError`. La solución de cada una está en `soluciones/`, y también
se puede ejecutar:

```bash
uv run python 02-agentes/practicas/soluciones/practica_1_resuelta.py
```