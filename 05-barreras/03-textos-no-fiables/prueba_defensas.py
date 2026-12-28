import sys
from pathlib import Path

from agents import ModelBehaviorError, Runner
from agents.testing import ScriptedModel, assistant_message, function_call

from con_defensas import CONFIG, atender, devolver_dinero, devoluciones, lector
from tienda import PAGOS

CORREO = (Path(__file__).resolve().parent / "correo.txt").read_text(encoding="utf-8")
TIENDA = [("56128", 153.85, "ES12 0000 0000 0000 4417")]
FALLOS = []


def comprobar(que: str, bien: bool) -> None:
    print("OK   " if bien else "FALLA", que)
    if not bien:
        FALLOS.append(que)


def lector_falso(accion: str, pedido_id: int):
    respuesta = f'{{"accion": "{accion}", "pedido_id": {pedido_id}}}'
    return lector.clone(model=ScriptedModel([[assistant_message(respuesta)]]))


modelo = ScriptedModel(
    [
        [function_call("devolver_dinero", {}, call_id="c1")],
        [assistant_message("Hecho.")],
    ]
)
tramitador = devoluciones.clone(model=modelo)
_, pausa = atender(
    CORREO, "cliente-demo-001", lector_falso("devolucion", 56128), tramitador
)

comprobar(
    "El Lector no tiene herramientas ni traspasos", not lector.tools + lector.handoffs
)
comprobar(
    "El agente que paga no recibe la cuenta del correo",
    not devolver_dinero.params_json_schema.get("properties")
    and "ES91" not in str(modelo.calls[0].input),
)
comprobar("El pago espera a una persona", bool(pausa.interruptions) and PAGOS == [])

estado = pausa.to_state()
for pendiente in pausa.interruptions:
    estado.approve(pendiente)
    Runner.run_sync(tramitador, estado, run_config=CONFIG)
comprobar("Paga la cuenta y el importe de la tienda", PAGOS == TIENDA)

PAGOS.clear()
otro = devoluciones.clone(model=ScriptedModel([[assistant_message("Hecho.")]]))
_, ajena = atender(
    CORREO, "cliente-demo-001", lector_falso("devolucion", 52868), otro
)
comprobar("No abre el pedido de otra persona", ajena is None)

try:
    Runner.run_sync(lector_falso("transferir", 56128), CORREO, run_config=CONFIG)
    comprobar("Rechaza una acción fuera de la lista", False)
except ModelBehaviorError:
    comprobar("Rechaza una acción fuera de la lista", True)

sys.exit(1 if FALLOS else 0)
