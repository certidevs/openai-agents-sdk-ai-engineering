# Agentes en entornos aislados

`arreglar.py` da a un `SandboxAgent` una copia de la carpeta `tienda` en un contenedor Docker sin
red, para que ejecute las pruebas y arregle `envio.py` sin tocar tu copia; deja el fichero
corregido en `resultado/` y el `estado.json` que reanuda `seguir.py`. `entorno.py` crea y bautiza
los contenedores, `fuera.py` comprueba qué alcanza cada cliente y `capacidades.py` lista las
herramientas de cada capacidad y hace esperar una orden a una persona, con modelo simulado.

```bash
uv sync --group docker
docker pull python:3.14-slim
uv run python 07-voz-y-produccion/03-entornos-aislados/capacidades.py
uv run python 07-voz-y-produccion/03-entornos-aislados/arreglar.py
```

`arreglar.py` llama a la API y necesita Docker en marcha; `capacidades.py` levanta un contenedor
pero no sale a internet. El cliente local de `fuera.py` se prueba en Linux, dentro de un
contenedor desechable: el comando está en la lección.
