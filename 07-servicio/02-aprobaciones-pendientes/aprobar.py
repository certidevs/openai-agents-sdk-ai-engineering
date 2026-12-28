import asyncio
import sys

from agents import Runner, RunState

from almacen import conectar, consumir
from devoluciones import CONFIG, VERSION, agente


async def main(solicitud_id: str, persona: str):
    db = conectar()
    if not consumir(db, solicitud_id, persona):
        print(f"{persona}: rechazada (no existe, no es tuya o ya se usó)")
        return
    guardado, version = db.execute(
        "SELECT estado_sdk, version FROM solicitudes WHERE id = ?", (solicitud_id,)
    ).fetchone()
    if version != VERSION:
        print(f"{persona}: la solicitud es de otra versión del agente, revísala a mano")
        return
    estado = await RunState.from_string(agente, guardado)
    for propuesta in estado.get_interruptions():
        estado.approve(propuesta)
    resultado = await Runner.run(agente, estado, run_config=CONFIG)
    tokens = resultado.context_wrapper.usage.total_tokens
    print(f"{persona}: reanudada ({tokens} tokens). {resultado.final_output}")


asyncio.run(main(*sys.argv[1:3]))
