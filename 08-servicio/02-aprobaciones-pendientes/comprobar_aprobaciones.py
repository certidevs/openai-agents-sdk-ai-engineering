import asyncio
from pathlib import Path

from agents import Runner, RunState
from agents.testing import ModelStep, ScriptedModel, assistant_message, function_call

import almacen
from devoluciones import CONFIG, agente

PRUEBA = Path(__file__).resolve().parent / "prueba.db"
PRUEBA.unlink(missing_ok=True)
almacen.BASE = str(PRUEBA)
argumentos = {"pedido_id": "56128", "importe": 153.85}
agente.model = ScriptedModel(
    [
        [function_call("reembolsar", argumentos, call_id="c1")],
        ModelStep.raise_error(ConnectionError("red caída")),
        [assistant_message("Hecho.")],
    ]
)


async def reanudar(guardado: str):
    estado = await RunState.from_string(agente, guardado)
    estado.approve(estado.get_interruptions()[0])
    return await Runner.run(agente, estado, run_config=CONFIG)


async def main():
    pausa = await Runner.run(agente, "Devuelve el 56128", run_config=CONFIG)
    guardado = pausa.to_state().to_string()
    db = almacen.conectar()
    with db:
        db.execute("INSERT INTO solicitudes (id, aprobador) VALUES ('s1', 'marta')")
    for persona in ("pablo", "marta", "marta"):
        print(f"{persona} consume: {almacen.consumir(db, 's1', persona)}")
    try:
        await reanudar(guardado)
    except ConnectionError as error:
        print("Cae la red tras pagar:", error)
    with db:
        db.execute("UPDATE solicitudes SET situacion = 'pendiente' WHERE id = 's1'")
    print("Reintento consume:", almacen.consumir(db, "s1", "marta"))
    resultado = await reanudar(guardado)
    for item in resultado.new_items:
        if item.type == "tool_call_output_item":
            print("La herramienta responde:", item.output)
    print("Reembolsos:", db.execute("SELECT COUNT(*) FROM reembolsos").fetchone()[0])


asyncio.run(main())
