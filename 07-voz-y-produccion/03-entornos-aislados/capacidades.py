import asyncio

from agents import RunConfig, Runner
from agents.sandbox import Manifest, SandboxAgent, SandboxRunConfig
from agents.sandbox.capabilities import Capabilities, Filesystem, Shell
from agents.testing import ScriptedModel, assistant_message, function_call

from entorno import CLIENTE, crear


def pedir_permiso(herramientas):
    herramientas.exec_command.needs_approval = True  # cada orden espera a una persona


CASOS = {
    "Shell()": [Shell()],
    "Filesystem()": [Filesystem()],
    "Filesystem(), Shell()": [Filesystem(), Shell()],
    "las predeterminadas": Capabilities.default(),
}


async def preguntar(sesion, capacidades, respuesta):
    modelo = ScriptedModel([[respuesta]])
    resultado = await Runner.run(
        SandboxAgent(name="Arreglos", model=modelo, capabilities=capacidades),
        "hola",
        run_config=RunConfig(
            sandbox=SandboxRunConfig(session=sesion), tracing_disabled=True
        ),
    )
    return modelo, resultado


async def main():
    sesion = await crear(Manifest())
    try:
        async with sesion:
            for nombre, capacidades in CASOS.items():
                modelo, _ = await preguntar(sesion, capacidades, assistant_message("listo"))
                herramientas = [t.name for t in modelo.last_call.tools]
                print(f"{nombre:23} {', '.join(herramientas)}")
            borrar = function_call("exec_command", {"cmd": "rm -rf tienda"}, call_id="c1")
            con_permiso = [Shell(configure_tools=pedir_permiso)]
            _, resultado = await preguntar(sesion, con_permiso, borrar)
            for pendiente in resultado.interruptions:
                print(f"en espera de una persona: {pendiente.name} {pendiente.arguments}")
    finally:
        await CLIENTE.delete(sesion)


asyncio.run(main())
