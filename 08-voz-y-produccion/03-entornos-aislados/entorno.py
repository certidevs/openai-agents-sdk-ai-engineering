import docker
from agents.sandbox.sandboxes.docker import DockerSandboxClient, DockerSandboxClientOptions

MOTOR = docker.from_env()
CLIENTE = DockerSandboxClient(MOTOR)
OPCIONES = DockerSandboxClientOptions(image="python:3.14-slim", network_mode="none")


def bautizar(sesion):
    """El SDK pone nombres al azar a los contenedores: este se reconoce."""
    contenedor = MOTOR.containers.get(sesion.state.container_id)
    contenedor.rename(f"cac-atencion-{contenedor.short_id}")
    return sesion


async def crear(manifest, **opciones):
    return bautizar(await CLIENTE.create(options=OPCIONES, manifest=manifest, **opciones))
