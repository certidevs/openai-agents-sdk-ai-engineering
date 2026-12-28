# Módulo 3. Herramientas

Lo que el agente puede hacer: funciones tuyas, herramientas que ejecuta OpenAI y
servidores MCP de terceros.

| Lección | Carpeta |
|---|---|
| Herramientas de función | [`01-herramientas-de-funcion`](01-herramientas-de-funcion/) |
| Herramientas alojadas | [`02-herramientas-alojadas`](02-herramientas-alojadas/) |
| Conectar servidores MCP | [`03-servidores-mcp`](03-servidores-mcp/) |
| MCP remoto: tu programa o OpenAI llaman al servidor | [`04-mcp-remoto`](04-mcp-remoto/) |
| Un agente con herramientas propias | [`05-agente-con-herramientas`](05-agente-con-herramientas/) |

Los ejemplos usan los datos de Brújula que se descargan con
`uv run python datos/descargar.py` y se ejecutan desde la carpeta del
repositorio, con la clave en `.env`.

Además de las lecciones, esta carpeta tiene tres extras:

- [`chuleta.md`](chuleta.md): herramientas, filtros y aprobación, en tabla.
- [`plantillas/`](plantillas/): [`auditoria.py`](plantillas/auditoria.py), el
  registro de lo que hacen las herramientas, con sus pruebas en
  [`../tests`](../tests).
- [`practicas/`](practicas/): dos prácticas nuevas para rellenar, con su solución
  en `practicas/soluciones/`. El detalle está en
  [`practicas/README.md`](practicas/README.md).

## Las pruebas de este módulo

`05-agente-con-herramientas/test_tienda.py` son pruebas de verdad, con
`pytest`. Pasan sin clave y sin red, y son el modelo para probar las tuyas:

```bash
uv run pytest -q
```