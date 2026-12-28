# Módulo 8. Servicio

Publicar el agente para varios clientes y guardar las aprobaciones
pendientes sin que una segunda aprobación pague dos veces.

| Lección | Carpeta |
|---|---|
| Servicio web: el agente contesta a varios clientes | [`01-servicio-web`](01-servicio-web/) |
| Aprobaciones pendientes: guardar la solicitud y cerrar | [`02-aprobaciones-pendientes`](02-aprobaciones-pendientes/) |

Los ejemplos usan los datos de Brújula que se descargan con
`uv run python datos/descargar.py` y se ejecutan desde la carpeta del
repositorio, con la clave en `.env`. El módulo 1 usa FastAPI, uvicorn y
httpx, que ya vienen en las dependencias del repositorio.

Además de las lecciones, este módulo no tiene prácticas ni plantillas: su
comprobación es la que llevan cada carpeta, con modelos simulados y sin
gastar saldo.
