# Módulo 4. Orquestación

Repartir el trabajo entre varios agentes: traspasos, especialistas que se
consultan como herramientas y los patrones que deciden quién habla.

| Lección | Carpeta |
|---|---|
| Traspasos entre agentes | [`01-traspasos`](01-traspasos/) |
| Agentes como herramientas | [`02-agentes-como-herramientas`](02-agentes-como-herramientas/) |
| Patrones de orquestación: quién decide el siguiente paso | [`03-patrones`](03-patrones/) |
| Un sistema de atención con tres agentes | [`04-sistema-de-atencion`](04-sistema-de-atencion/) |

Los ejemplos usan los datos de Brújula que se descargan con
`uv run python datos/descargar.py` y se ejecutan desde la carpeta del
repositorio, con la clave en `.env`.

Además de las lecciones, esta carpeta tiene tres extras:

- [`chuleta.md`](chuleta.md): traspasos, especialistas y patrones, en tabla.
- [`plantillas/`](plantillas/): [`repartidor.py`](plantillas/repartidor.py), el
  reparto de la bandeja por reglas, con sus pruebas en
  [`../tests`](../tests).
- [`practicas/`](practicas/): dos prácticas nuevas para rellenar, con su solución
  en `practicas/soluciones/`. El detalle está en
  [`practicas/README.md`](practicas/README.md).

## Antes de añadir el cuarto agente

Este es el módulo que más saldo gasta del repositorio, y la lección lo mide a
propósito. Ejecuta primero lo que no cuesta: `comprobar_traspaso.py`,
`comprobar_entrada.py`, `comprobar_ruta.py` y `comprobar_sistema.py`.