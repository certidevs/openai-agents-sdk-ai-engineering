# Módulo 1. Fundamentos

Qué hace el SDK por ti, cómo se instala, el primer agente y las tres formas de
ejecutarlo.

| Lección | Carpeta |
|---|---|
| Introducción: qué es el SDK y qué piezas tiene | [`01-introduccion`](01-introduccion/) |
| Instalación y configuración | [`02-instalacion`](02-instalacion/) |
| Tu primer agente | [`03-primer-agente`](03-primer-agente/) |
| Cómo se ejecuta un agente: el bucle y sus resultados | [`04-ejecucion`](04-ejecucion/) |

Los ejemplos usan los datos de Brújula que se descargan con
`uv run python datos/descargar.py` y se ejecutan desde la carpeta del
repositorio, con la clave en `.env`. Las carpetas que llaman a un modelo llevan
su copia de `ajustes.py`, igual que el proyecto de cada lección en el curso: así
se puede ejecutar la carpeta sin más pasos.

Además de las lecciones, esta carpeta tiene tres extras:

- [`chuleta.md`](chuleta.md): las piezas del SDK y los campos del resultado, en tabla.
- [`plantillas/`](plantillas/): [`configuracion.py`](plantillas/configuracion.py) y
  [`aplicacion.py`](plantillas/aplicacion.py), el esqueleto de una aplicación con
  sus pruebas en [`../tests`](../tests).
- [`practicas/`](practicas/): dos prácticas nuevas para rellenar, con su solución en
  `practicas/soluciones/`. El detalle está en
  [`practicas/README.md`](practicas/README.md).