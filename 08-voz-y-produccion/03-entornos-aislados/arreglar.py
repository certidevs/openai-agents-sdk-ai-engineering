import asyncio
import json
from pathlib import Path

from agents import RunConfig, Runner
from agents.sandbox import Manifest, SandboxAgent, SandboxRunConfig
from agents.sandbox.capabilities import Filesystem, Shell
from agents.sandbox.entries import LocalDir
from agents.sandbox.snapshot import LocalSnapshotSpec
from dotenv import load_dotenv

from entorno import CLIENTE, crear

load_dotenv()

# En este repositorio los ejemplos se ejecutan desde la raíz, así que la copia de
# tienda, las copias del entorno y el estado se guardan junto a este fichero.
AQUI = Path(__file__).resolve().parent

AGENTE = SandboxAgent(
    name="Arreglos",
    model="gpt-6-luna",
    instructions="""Ejecuta las pruebas de la carpeta tienda. La primera llamada debe
mostrar el fallo esperado sin marcar la herramienta como error: ejecuta `python -m
unittest; test $? -eq 1`. Cambia solo `tienda/envio.py`: el envío gratis empieza en
60 €, incluido ese importe. Ejecuta `python -m unittest` otra vez y explica el cambio
en una frase. El proyecto ya contiene la carpeta tienda; no busques fuera del proyecto.""",
    capabilities=[Filesystem(), Shell()],
)


def resumen(item):
    """Qué herramienta ha pedido el modelo y con qué."""
    pedido = item.raw_item
    if pedido.name == "exec_command":
        return f"exec_command: {json.loads(pedido.arguments)['cmd']}"
    cambios = [" ".join(x.split()) for x in pedido.input.splitlines() if x[:1] in "+-"]
    return f"{pedido.name}: {' | '.join(cambios)}"


async def main():
    sesion = await crear(
        Manifest(entries={"tienda": LocalDir(src=AQUI / "tienda")}),  # una copia
        snapshot=LocalSnapshotSpec(base_path=AQUI / "copias"),
    )
    try:
        async with sesion:
            resultado = await Runner.run(
                AGENTE,
                "Hay una prueba que falla. Arréglala.",
                run_config=RunConfig(
                    sandbox=SandboxRunConfig(session=sesion), tracing_disabled=True
                ),
            )
            corregido = (await sesion.read(Path("tienda/envio.py"))).read()
            estado = CLIENTE.serialize_session_state(sesion.state)
    finally:
        await CLIENTE.delete(sesion)

    (AQUI / "resultado").mkdir(exist_ok=True)
    (AQUI / "resultado" / "envio.py").write_bytes(corregido)
    (AQUI / "estado.json").write_text(json.dumps(estado), encoding="utf-8")
    for item in resultado.new_items:
        if item.type == "tool_call_item":
            print("->", resumen(item))
    uso = resultado.context_wrapper.usage
    print(f"peticiones: {uso.requests}, tokens: {uso.input_tokens} y {uso.output_tokens}")


asyncio.run(main())
