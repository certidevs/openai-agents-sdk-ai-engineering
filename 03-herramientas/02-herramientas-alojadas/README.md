# Herramientas alojadas

Las tres herramientas que ejecuta OpenAI: búsqueda web, búsqueda en un almacén de ficheros e intérprete de código. `buscar_web.py` la limita a un dominio, `politicas_buscar.py` sube las políticas a un almacén y las borra al terminar, y `codigo_catalogo.py` le da el catálogo y comprueba su respuesta en local.

`catalogo_tokens.py` mide cuántos tokens cuesta dar veinte herramientas al agente, y compara las activas, las condicionales y las diferidas con `ToolSearchTool`. `comprobar_alojadas.py` monta las tres sin ejecutarlas y no gasta nada.

```bash
uv run python 03-herramientas/02-herramientas-alojadas/comprobar_alojadas.py
```

Los ficheros que suben a tu cuenta los borran al terminar, en un `finally`. Si se corta la ejecución a mitad, bórralos a mano desde la consola de OpenAI.