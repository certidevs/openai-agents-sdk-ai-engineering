# Módulo 7. Voz y producción

Poner voz al asistente, dejar que el agente trabaje en un entorno aislado y saber cuánto
cuesta y cuándo cortar antes de abrirlo a clientes.

| Lección | Carpeta |
|---|---|
| Agentes de voz y en tiempo real | [`01-agentes-de-voz`](01-agentes-de-voz/) |
| Un agente de voz básico | [`02-agente-de-voz-basico`](02-agente-de-voz-basico/) |
| Agentes en entornos aislados | [`03-entornos-aislados`](03-entornos-aislados/) |
| Coste, latencia y límites | [`04-coste-y-latencia`](04-coste-y-latencia/) |
| Lista de comprobación antes de producción | [`05-lista-de-comprobacion`](05-lista-de-comprobacion/) |

Los ejemplos usan los datos de Brújula que se descargan con
`uv run python datos/descargar.py` y se ejecutan desde la carpeta del repositorio, con la
clave en `.env`. Las lecciones se trabajan en el proyecto `atencion`; aquí el mismo código
está en scripts, con su copia de lo que comparte.

Este módulo es el que más bibliotecas necesita, así que las trae en dos grupos aparte y
`uv sync` no los instala:

```bash
uv sync --group voz      # Piper, soundfile y scipy: los ejemplos de voz
uv sync --group docker   # el cliente de Docker de los entornos aislados
```

Además de las lecciones, esta carpeta tiene tres extras:

- [`chuleta.md`](chuleta.md): voz, tiempo real, entornos aislados y coste, en tabla.
- [`plantillas/`](plantillas/): [`comprobaciones.py`](plantillas/comprobaciones.py), el
  que ejecuta la lista de comprobación y escribe su informe, y
  [`interruptor.py`](plantillas/interruptor.py), el apagado a mano con su respuesta de
  reserva. Los dos llevan sus pruebas en [`../tests`](../tests).
- [`practicas/`](practicas/): tres prácticas nuevas para rellenar, con su solución en
  `practicas/soluciones/`. El detalle está en
  [`practicas/README.md`](practicas/README.md).

## Lo que se paga y lo que no

La mitad de este módulo se ejecuta sin gastar: `prueba_voz.py`, `prueba_llamada.py`,
`capacidades.py`, `prueba_presupuesto.py`, `revisar.py` y las pruebas usan modelos
simulados o ficheros. Lo que llama a la API son `tuberia.py`, `tiempo_real.py`, `basico.py`,
`comparar.py`, `numeros.py`, `arreglar.py`, `costes.py`, `espia.py`, `cache.py`,
`presupuesto.py` y `atender.py`, y la cuenta está en la tabla
[Lo que gasta saldo](../README.md#lo-que-gasta-saldo) del repositorio.

Una advertencia del módulo: el tiempo que marca un reloj no se puede comparar entre dos
programas si sus ceros están en momentos distintos, y una ejecución no mide la tasa de
aciertos de un modelo.
