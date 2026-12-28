# Prácticas del módulo 6

Tres prácticas nuevas sobre lo que la lección mide pero no te deja escribir: las
llamadas que se quedan a medias, el tiempo de cada tramo y la regla de un caso.
Las tres usan modelos simulados o datos escritos a mano, así que no gastan saldo
y se pueden ejecutar las veces que haga falta.

| Práctica | Qué resuelve |
|---|---|
| `practica_1.py` | Encontrar las llamadas a herramientas que se quedan sin resultado |
| `practica_2.py` | Sumar el tiempo de los tramos y saber dónde se va |
| `practica_3.py` | Escribir la regla de un caso y sus motivos |

El enunciado está al principio de cada fichero y las comprobaciones, al final.
Rellena las funciones donde pone `raise NotImplementedError` y ejecuta, desde la
carpeta del repositorio:

```bash
uv run python 06-sesiones-y-trazas/practicas/practica_1.py
uv run python 06-sesiones-y-trazas/practicas/practica_2.py
uv run python 06-sesiones-y-trazas/practicas/practica_3.py
```

Mientras queden funciones sin resolver, el script para con un `NotImplementedError`
que dice cuál falta. En la primera, la comprobación que importa es la del final:
una ejecución que se para pidiendo aprobación deja la llamada sin resultado en la
sesión. En la segunda, las cuentas se prueban primero con tramos escritos a mano,
con números exactos, y después con los de una ejecución de verdad. En la tercera,
fíjate en `motivos`: una regla que solo dice que no vale obliga a releer la
respuesta para enterarse de por qué.

La solución de cada una está en `soluciones/`, y también se puede ejecutar:

```bash
uv run python 06-sesiones-y-trazas/practicas/soluciones/practica_1_resuelta.py
```