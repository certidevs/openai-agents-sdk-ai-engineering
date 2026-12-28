# Módulo 5. Barreras

Parar lo que no debe pasar: antes de llamar al modelo, mientras ejecuta, en lo
que la herramienta devuelve y cuando algo falla.

| Lección | Carpeta |
|---|---|
| Barreras de entrada y de salida | [`01-barreras-de-entrada-y-salida`](01-barreras-de-entrada-y-salida/) |
| Barreras en las herramientas | [`02-barreras-de-herramientas`](02-barreras-de-herramientas/) |
| Textos no fiables: el correo no decide el pago | [`03-textos-no-fiables`](03-textos-no-fiables/) |
| Pausar una ejecución para pedir aprobación | [`04-aprobacion-humana`](04-aprobacion-humana/) |
| Errores y límites de una ejecución | [`05-errores`](05-errores/) |

Los ejemplos usan los datos de Brújula que se descargan con
`uv run python datos/descargar.py` y se ejecutan desde la carpeta del
repositorio, con la clave en `.env`.

Además de las lecciones, esta carpeta tiene tres extras:

- [`chuleta.md`](chuleta.md): barreras, aprobación y excepciones, en tabla.
- [`plantillas/`](plantillas/): [`cliente_reintentos.py`](plantillas/cliente_reintentos.py),
  un cliente con reintentos, registro y respuesta de reserva, con sus pruebas en
  [`../tests`](../tests).
- [`practicas/`](practicas/): dos prácticas nuevas para rellenar, con su solución
  en `practicas/soluciones/`. El detalle está en
  [`practicas/README.md`](practicas/README.md).

## Una barrera no es una instrucción

En este módulo el control está siempre en el código: una herramienta marcada
con `needs_approval`, una barrera que rechaza el contenido o un límite que corta
la ejecución. Las instrucciones piden cosas; el código las cumple o no.