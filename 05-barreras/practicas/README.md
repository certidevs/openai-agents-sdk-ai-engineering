# Prácticas del módulo 5

Dos prácticas nuevas sobre controles. Las dos usan modelos simulados, así que no
gastan saldo y se pueden ejecutar las veces que haga falta.

| Práctica | Qué resuelve |
|---|---|
| `practica_1.py` | Una barrera de salida que no deja pasar importes inventados |
| `practica_2.py` | Pedir revisión solo a partir de un importe |

El enunciado está al principio de cada fichero y las comprobaciones, al final.
Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde la
carpeta del repositorio:

```bash
uv run python 05-barreras/practicas/practica_1.py
uv run python 05-barreras/practicas/practica_2.py
```

En las dos, la comprobación que importa es la que dice que algo NO pasó: la
salida que se queda dentro y el reembolso que no se ejecuta. Un control que solo
se comprueba cuando funciona no está probado. Mientras queden funciones sin
resolver, el script para con un `NotImplementedError`. La solución de cada una
está en `soluciones/`, y también se puede ejecutar:

```bash
uv run python 05-barreras/practicas/soluciones/practica_1_resuelta.py
```