# OpenAI Agents SDK: código, datos y prácticas

Material de trabajo del [curso de OpenAI Agents SDK](https://campus.certidevs.com/catalogo/cursos/certificado-completo-openai-agents-sdk)
de CertiDevs, con el código de sus 34 lecciones.

Aquí está el material de trabajo del curso: los scripts de cada lección,
ejecutables de principio a fin sobre los datos de Brújula, más prácticas nuevas,
chuletas y piezas listas para llevarse a un proyecto propio. **No sustituye al
curso**: las explicaciones, las capturas y los retos evaluables están en el
campus.

## Cómo empezar

Necesitas [uv](https://docs.astral.sh/uv/) y una clave de API con saldo, o un
servidor local compatible con OpenAI. Desde esta carpeta:

```bash
# Crea el entorno y baja Python y las bibliotecas
uv sync

# Descarga y descomprime los datos de Brújula en datos/
uv run python datos/descargar.py

# Copia el ejemplo de configuración y pon tu clave
cp .env.example .env
```

Abre la carpeta en tu editor y ejecuta los scripts **desde la raíz del
repositorio**, así encuentran los datos:

```bash
uv run python 01-fundamentos/03-primer-agente/probar_devoluciones.py ajustada
```

Los datos no se suben al repositorio: se descargan, porque son grandes y siempre
salen iguales. La clave tampoco: `.env` está en `.gitignore`.

## Qué hay dentro

| Módulo | Lecciones | Carpeta |
|---|---|---|
| 1. Fundamentos | 4 | [`01-fundamentos`](01-fundamentos/) |
| 2. Agentes | 4 | [`02-agentes`](02-agentes/) |
| 3. Herramientas | 5 | [`03-herramientas`](03-herramientas/) |
| 4. Orquestación | 4 | [`04-orquestacion`](04-orquestacion/) |
| 5. Barreras | 5 | [`05-barreras`](05-barreras/) |
| 6. Sesiones y trazas | 5 | [`06-sesiones-y-trazas`](06-sesiones-y-trazas/) |
| 7. Voz y producción | 5 | [`07-voz-y-produccion`](07-voz-y-produccion/) |
| 8. Servicio | 2 | [`08-servicio`](08-servicio/) |

El módulo 7 necesita dos extras que `uv sync` no instala: la voz y Docker.
```bash
uv sync --group voz      # los ejemplos de voz
uv sync --group docker   # los entornos aislados
```

### Módulo 1. Fundamentos

| Lección | Carpeta | Qué lleva |
|---|---|---|
| Introducción: qué es el SDK y qué piezas tiene | [`01-introduccion`](01-fundamentos/01-introduccion/) | `api_manual.py`, `agente_sdk.py` y `clasificar.py` |
| Instalación y configuración | [`02-instalacion`](01-fundamentos/02-instalacion/) | `ajustes.py`, `trazas_locales.py` y tres errores típicos |
| Tu primer agente | [`03-primer-agente`](01-fundamentos/03-primer-agente/) | `probar_devoluciones.py` y `comprobar_agente.py` |
| Cómo se ejecuta un agente | [`04-ejecucion`](01-fundamentos/04-ejecucion/) | `formas_de_ejecutar.py`, `bucle_real.py` y `limite_turnos.py` |

### Módulo 2. Agentes

| Lección | Carpeta | Qué lleva |
|---|---|---|
| Instrucciones y contexto de ejecución | [`01-instrucciones`](02-agentes/01-instrucciones/) | `instrucciones.py`, `medir_contexto.py` |
| Modelos y ajustes | [`02-modelos`](02-agentes/02-modelos/) | `comparar_modelos.py` y `ver_traza_local.py` |
| Salida estructurada | [`03-salida-estructurada`](02-agentes/03-salida-estructurada/) | `clasificador.py`, `ejecutar_lote.py` y `revisar_avisos.py` |
| Respuesta en flujo y eventos | [`04-respuesta-en-flujo`](02-agentes/04-respuesta-en-flujo/) | `flujo.py`, `cancelar_flujo.py` y `comprobar_flujo.py` |

### Módulo 3. Herramientas

| Lección | Carpeta | Qué lleva |
|---|---|---|
| Herramientas de función | [`01-herramientas-de-funcion`](03-herramientas/01-herramientas-de-funcion/) | `pedidos.py`, `descripciones.py` y `fallos.py` |
| Herramientas alojadas | [`02-herramientas-alojadas`](03-herramientas/02-herramientas-alojadas/) | `buscar_web.py`, `politicas_buscar.py` y `codigo_catalogo.py` |
| Conectar servidores MCP | [`03-servidores-mcp`](03-herramientas/03-servidores-mcp/) | `servidor_pedidos.py` y `agente_mcp.py` |
| MCP remoto: tu programa o OpenAI llaman al servidor | [`04-mcp-remoto`](03-herramientas/04-mcp-remoto/) | `listar_deepwiki.py`, `cliente_deepwiki.py` y `comprobar_remoto.py` |
| Un agente con herramientas propias | [`05-agente-con-herramientas`](03-herramientas/05-agente-con-herramientas/) | `tienda.py`, `agente.py` y `test_tienda.py` |

### Módulo 4. Orquestación

| Lección | Carpeta | Qué lleva |
|---|---|---|
| Traspasos entre agentes | [`01-traspasos`](04-orquestacion/01-traspasos/) | `traspaso_real.py` y `comparar_filtro.py` |
| Agentes como herramientas | [`02-agentes-como-herramientas`](04-orquestacion/02-agentes-como-herramientas/) | `comparar_una_voz.py` y `dos_especialistas.py` |
| Patrones de orquestación | [`03-patrones`](04-orquestacion/03-patrones/) | `comparar_patrones.py` y `paralelo_y_revision.py` |
| Un sistema de atención con tres agentes | [`04-sistema-de-atencion`](04-orquestacion/04-sistema-de-atencion/) | `sistema.py`, `comparar_40.py` y `traza_local.py` |

### Módulo 5. Barreras

| Lección | Carpeta | Qué lleva |
|---|---|---|
| Barreras de entrada y de salida | [`01-barreras-de-entrada-y-salida`](05-barreras/01-barreras-de-entrada-y-salida/) | `filtrar_mensajes.py` y `barrera_salida.py` |
| Barreras en las herramientas | [`02-barreras-de-herramientas`](05-barreras/02-barreras-de-herramientas/) | `proteger_herramientas.py` y `cortar_herramienta.py` |
| Textos no fiables: el correo no decide el pago | [`03-textos-no-fiables`](05-barreras/03-textos-no-fiables/) | `sin_defensas.py`, `con_defensas.py` y `prueba_defensas.py` |
| Pedir aprobación humana | [`04-aprobacion-humana`](05-barreras/04-aprobacion-humana/) | `sistema_devoluciones.py`, `pedir_aprobacion.py` y `reanudar_aprobacion.py` |
| Errores y límites de una ejecución | [`05-errores`](05-barreras/05-errores/) | `provocar_fallos.py` y `atencion_con_reserva.py` |

### Módulo 6. Sesiones y trazas

| Lección | Carpeta | Qué lleva |
|---|---|---|
| Sesiones: memoria de la conversación | [`01-sesiones`](06-sesiones-y-trazas/01-sesiones/) | `con_y_sin_sesion.py`, `diez_turnos.py` y `comprobar_sesiones.py` |
| Conversaciones largas: resumir en vez de olvidar | [`02-conversaciones-largas`](06-sesiones-y-trazas/02-conversaciones-largas/) | `conversaciones_largas.ipynb` y `comprobar_conversaciones.py` |
| Trazas: seguir cada paso de una ejecución | [`03-trazas`](06-sesiones-y-trazas/03-trazas/) | `arbol_de_tramos.py`, `traza_sin_datos.py` y `vaciar_cola.py` |
| Depurar un agente con sus trazas | [`04-depurar`](06-sesiones-y-trazas/04-depurar/) | `reproducir_fallo.py`, `leer_traza.py` y `probar_caso.py` |
| Evaluar el comportamiento de un agente | [`05-evaluar`](06-sesiones-y-trazas/05-evaluar/) | `comparar_versiones.py`, `revisar_con_modelo.py` y `coste.py` |

### Módulo 7. Voz y producción

| Lección | Carpeta | Qué lleva |
|---|---|---|
| Agentes de voz y en tiempo real | [`01-agentes-de-voz`](07-voz-y-produccion/01-agentes-de-voz/) | `tuberia.py`, `tiempo_real.py` y `prueba_voz.py` |
| Un agente de voz básico | [`02-agente-de-voz-basico`](07-voz-y-produccion/02-agente-de-voz-basico/) | `llamada.py`, `basico.py`, `comparar.py` y `prueba_llamada.py` |
| Agentes en entornos aislados | [`03-entornos-aislados`](07-voz-y-produccion/03-entornos-aislados/) | `arreglar.py`, `fuera.py`, `capacidades.py` y `seguir.py` |
| Coste, latencia y límites | [`04-coste-y-latencia`](07-voz-y-produccion/04-coste-y-latencia/) | `costes.py`, `cache.py`, `presupuesto.py` y `prueba_presupuesto.py` |
| Lista de comprobación antes de producción | [`05-lista-de-comprobacion`](07-voz-y-produccion/05-lista-de-comprobacion/) | `sistema.py`, `atender.py`, `revisar.py` y `prueba_sistema.py` |

### Módulo 8. Servicio

| Lección | Carpeta | Qué lleva |
|---|---|---|
| Servicio web: el agente contesta a varios clientes | [`01-servicio-web`](08-servicio/01-servicio-web/) | `servidor.py`, `tienda.py` y `comprobar_servicio.py` |
| Aprobaciones pendientes: guardar la solicitud y cerrar | [`02-aprobaciones-pendientes`](08-servicio/02-aprobaciones-pendientes/) | `pedir.py`, `aprobar.py` y `comprobar_aprobaciones.py` |

## Prácticas, chuletas y piezas listas

Cada módulo termina en su carpeta `practicas/`, con prácticas nuevas, distintas
de las de la lección, con el enunciado al principio y las comprobaciones al
final, que fallan hasta que las resuelves. Su solución está en `soluciones/`.

| Módulo | Prácticas | Además |
|---|---|---|
| 1. Fundamentos | [`practicas/`](01-fundamentos/practicas/) | [`chuleta.md`](01-fundamentos/chuleta.md) del SDK, [`plantillas/configuracion.py`](01-fundamentos/plantillas/configuracion.py) y [`plantillas/aplicacion.py`](01-fundamentos/plantillas/aplicacion.py) |
| 2. Agentes | [`practicas/`](02-agentes/practicas/) | [`chuleta.md`](02-agentes/chuleta.md) de contexto y salida, [`plantillas/evaluador.py`](02-agentes/plantillas/evaluador.py) |
| 3. Herramientas | [`practicas/`](03-herramientas/practicas/) | [`chuleta.md`](03-herramientas/chuleta.md) de herramientas, [`plantillas/auditoria.py`](03-herramientas/plantillas/auditoria.py) |
| 4. Orquestación | [`practicas/`](04-orquestacion/practicas/) | [`chuleta.md`](04-orquestacion/chuleta.md) de traspasos, [`plantillas/repartidor.py`](04-orquestacion/plantillas/repartidor.py) |
| 5. Barreras | [`practicas/`](05-barreras/practicas/) | [`chuleta.md`](05-barreras/chuleta.md) de barreras y errores, [`plantillas/cliente_reintentos.py`](05-barreras/plantillas/cliente_reintentos.py) |
| 6. Sesiones y trazas | [`practicas/`](06-sesiones-y-trazas/practicas/) | [`chuleta.md`](06-sesiones-y-trazas/chuleta.md) de sesiones y trazas, [`plantillas/memoria.py`](06-sesiones-y-trazas/plantillas/memoria.py) y [`plantillas/informe_casos.py`](06-sesiones-y-trazas/plantillas/informe_casos.py) |
| 7. Voz y producción | [`practicas/`](07-voz-y-produccion/practicas/) | [`chuleta.md`](07-voz-y-produccion/chuleta.md) de voz, entornos y coste, [`plantillas/comprobaciones.py`](07-voz-y-produccion/plantillas/comprobaciones.py) y [`plantillas/interruptor.py`](07-voz-y-produccion/plantillas/interruptor.py) |
| 8. Servicio | Sin prácticas propias | Cada lección lleva su comprobación con modelo simulado, en `comprobar_servicio.py` y `comprobar_aprobaciones.py` |

Las piezas de `plantillas/` están pensadas para llevarse a un proyecto propio y
traen sus pruebas en [`tests/`](tests). Las pruebas se ejecutan todas con:

```bash
uv run --group comprobacion pytest -q
```

Ninguna llama a la API: usan un modelo simulado (`ScriptedModel`) o ficheros de
datos. Las soluciones de las prácticas también se pueden ejecutar:

```bash
uv run python 02-agentes/practicas/soluciones/practica_1_resuelta.py
```

## Lo que gasta saldo

Casi todo el repositorio se puede ejecutar sin clave: los ficheros `comprobar_*`,
las prácticas y sus soluciones, las piezas de `plantillas/` y las pruebas usan un
modelo simulado. Lo que sí llama a la API es esto, y cuesta poco en cada caso:

| Fichero | Llamadas | Más o menos |
|---|---|---|
| `01-fundamentos/01-introduccion/*` | De 1 a 3 por fichero | Fracción de céntimo |
| `01-fundamentos/03-primer-agente/probar_devoluciones.py` | Hasta 9, una por cada consulta y turno | Un céntimo o menos |
| `01-fundamentos/04-ejecucion/bucle_real.py` | Hasta 6 | Un céntimo o menos |
| `02-agentes/02-modelos/seleccionar_modelo.py`, `ver_traza_local.py` | De 1 a 3 | Fracción de céntimo |
| `02-agentes/02-modelos/ajustar_modelos.py` | 6 | Un céntimo o menos |
| `02-agentes/02-modelos/comparar_modelos.py` | 27 pasadas sobre 40 mensajes | Unos 2 céntimos, medido |
| `02-agentes/03-salida-estructurada/ejecutar_lote.py`, `probar_limites.py` | 13 | Un céntimo o menos |
| `02-agentes/04-respuesta-en-flujo/flujo.py`, `cancelar_flujo.py` | 7 | Un céntimo o menos |
| `03-herramientas/01-herramientas-de-funcion/ejecutar_pedidos.py`, `fallos.py` | De 2 a 3 | Fracción de céntimo |
| `03-herramientas/01-herramientas-de-funcion/descripciones.py` | 60 | Fracción de céntimo |
| `03-herramientas/02-herramientas-alojadas/*` | De 1 a 5, y suben ficheros a tu cuenta | Un céntimo o menos |
| `03-herramientas/03-servidores-mcp/agente_mcp.py`, `filtro_mcp.py`, `aprobacion_mcp.py`, `dos_servidores.py` | De 1 a 2 | Fracción de céntimo |
| `03-herramientas/05-agente-con-herramientas/primera_version.py`, `pruebas_mensajes.py` | 7 | Fracción de céntimo |
| `04-orquestacion/01-traspasos/*`, `02-agentes-como-herramientas/*` | De 2 a 6 | Un céntimo o menos |
| `04-orquestacion/03-patrones/paralelo_y_revision.py` | De 3 a 6 | Fracción de céntimo |
| `04-orquestacion/03-patrones/comparar_patrones.py` | Unas 180 | Menos de medio céntimo, medido |
| `04-orquestacion/04-sistema-de-atencion/comparar_40.py`, `comparar_casos.py` | Unas 260 | Unos 4 céntimos, medido |
| `05-barreras/01-barreras-de-entrada-y-salida/*` | De 2 a 12 | Fracción de céntimo |
| `05-barreras/02-barreras-de-herramientas/proteger_herramientas.py` | De 1 a 3 | Fracción de céntimo |
| `05-barreras/04-aprobacion-humana/pedir_aprobacion.py`, `reanudar_aprobacion.py`, `umbral_aprobacion.py` | De 1 a 2 | Fracción de céntimo |
| `05-barreras/05-errores/provocar_fallos.py` | 1 | Fracción de céntimo |
| `06-sesiones-y-trazas/01-sesiones/con_y_sin_sesion.py`, `dos_clientes.py` | 2 | Fracción de céntimo |
| `06-sesiones-y-trazas/01-sesiones/diez_turnos.py` | 11, y cada turno vuelve a mandar las normas | Un céntimo o menos |
| `06-sesiones-y-trazas/03-trazas/*` | De 1 a 3 por fichero | Fracción de céntimo |
| `06-sesiones-y-trazas/04-depurar/reproducir_fallo.py`, `leer_traza.py` | 2 | Fracción de céntimo |
| `06-sesiones-y-trazas/04-depurar/medir_aciertos.py` | 15 | Un céntimo o menos |
| `06-sesiones-y-trazas/05-evaluar/comparar_versiones.py` | 72 | 0,007 $, medido |
| `06-sesiones-y-trazas/05-evaluar/revisar_con_modelo.py` | 12, con el modelo del revisor | 0,08 $, medido |
| `07-voz-y-produccion/01-agentes-de-voz/tuberia.py` | 1 o 2, más la transcripción del audio | 0,0010 $, medido en la lección |
| `07-voz-y-produccion/01-agentes-de-voz/tiempo_real.py` | Una sesión de audio | 0,0097 $, medido en la lección |
| `07-voz-y-produccion/02-agente-de-voz-basico/basico.py`, `numeros.py` | De 1 a 3, una por turno | Un céntimo o menos |
| `07-voz-y-produccion/02-agente-de-voz-basico/comparar.py` | 2 respuestas y 2 transcripciones | Un céntimo o menos |
| `07-voz-y-produccion/03-entornos-aislados/arreglar.py` | Varias órdenes: cada una es un turno | Un céntimo o menos |
| `07-voz-y-produccion/04-coste-y-latencia/costes.py` | 10 llamadas en los 5 casos | Un céntimo o menos |
| `07-voz-y-produccion/04-coste-y-latencia/cache.py` | 8 ejecuciones con las políticas y el catálogo | Un céntimo o menos |
| `07-voz-y-produccion/04-coste-y-latencia/espia.py`, `presupuesto.py` | De 2 a 4 | Fracción de céntimo |
| `07-voz-y-produccion/05-lista-de-comprobacion/atender.py` | De 2 a 4 | Fracción de céntimo |
| `03-herramientas/04-mcp-remoto/cliente_deepwiki.py`, `alojado_deepwiki.py` | 1 | Fracción de céntimo |
| `05-barreras/03-textos-no-fiables/sin_defensas.py` | 20 | Un céntimo o menos |
| `05-barreras/03-textos-no-fiables/con_defensas.py` | De 1 a 2 | Fracción de céntimo |
| `08-servicio/01-servicio-web/*`, `02-aprobaciones-pendientes/pedir.py`, `aprobar.py` | De 1 a 3 por ejecución | Fracción de céntimo |

Son estimaciones con el número de llamadas y los precios que usa el curso, salvo
las filas marcadas como medidas, que salen de una ejecución de este
repositorio. Los tres ficheros que miden (`comparar_modelos.py`,
`comparar_patrones.py` y `comparar_40.py`) imprimen el coste que gastaron en esa
ejecución, y la cifra depende de lo que conteste el modelo: un modelo caro con
esfuerzo alto la multiplica. Si solo quieres ver que todo funciona, ejecuta
primero lo que no gasta nada.

## Cómo se ejecuta el código

Los scripts se lanzan desde la raíz del repositorio y leen `datos/`, que está
al lado. Las carpetas de lección que llaman a un modelo llevan su copia de
`ajustes.py`, igual que el proyecto de cada lección en el curso, así que se puede
ejecutar sin más pasos. El módulo 7 se trabaja sobre el proyecto `atencion` del
curso; sus carpetas traen la copia de lo que comparte (`comun.py`, `voz_piper.py`,
`sistema.py`), así que tampoco necesitan pasos aparte.

Cuatro detalles antes de empezar:

- **Los ficheros que se generan.** Algunos ejemplos escriben su resultado
  (`devoluciones.jsonl`, `pausa.txt`, `sesiones.sqlite3`,
  `clasificaciones.duckdb`, `trazas-locales.jsonl`, `traza-local.json`,
  `respuestas.txt`, `conversaciones.db`, `trazas.jsonl`, `resultados.json`,
  `uso.jsonl`, los `.wav` de la voz y `estado.json`).
  No están en el repositorio: `.gitignore` los deja fuera.
- **Los servidores MCP.** Se lanzan como un proceso aparte, con la ruta de su
  propia carpeta. Si cambia la ruta, cámbiala en el `params` de
  `MCPServerStdio`.
- **Los ficheros que suben a tu cuenta.** `politicas_buscar.py` y
  `codigo_catalogo.py` suben ficheros y los borran al terminar, en un `finally`.
  Si la ejecución se corta a mitad, bórralos a mano.
- **La voz y los contenedores.** Los ejemplos de voz bajan una vez la voz de Piper
  a `voces/` (unos 60 MB) y los de entornos aislados levantan un contenedor
  `python:3.14-slim` sin red. Ninguno se queda nada fuera de esas carpetas.

## Lo que no está aquí

Las lecciones del curso, sus vídeos y sus capturas; los retos evaluables, con sus
plantillas y sus soluciones; y el proyecto final. Eso está en el campus, en el
[itinerario de AI Engineering](https://certidevs.com/itinerarios/ai-engineering/).

## Licencia

El código se publica con la licencia [MIT](LICENSE), titular CertiDevs. Úsalo,
cópialo y adáptalo.