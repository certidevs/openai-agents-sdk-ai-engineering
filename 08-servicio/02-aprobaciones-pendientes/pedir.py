import asyncio
import json
import secrets

from agents import Runner

from almacen import conectar
from devoluciones import CONFIG, VERSION, agente


async def main():
    pausa = await Runner.run(
        agente,
        "Devuelve 153,85 € del pedido 56128, con la recogida ya descontada.",
        run_config=CONFIG,
    )
    if not pausa.interruptions:
        print("El agente no ha propuesto ningún reembolso:", pausa.final_output)
        return
    propuesta = pausa.interruptions[0]
    solicitud_id = secrets.token_urlsafe(8)
    db = conectar()
    with db:
        db.execute(
            "INSERT INTO solicitudes (id, aprobador, version, estado_sdk) "
            "VALUES (?, ?, ?, ?)",
            (solicitud_id, "marta", VERSION, pausa.to_state().to_string()),
        )
    print(f"Solicitud {solicitud_id}: {pausa.last_agent.name} pide {propuesta.tool_name}")
    print("Argumentos:", json.loads(propuesta.arguments))
    print("La aprueba marta. El estado se queda en el servidor.")


asyncio.run(main())
