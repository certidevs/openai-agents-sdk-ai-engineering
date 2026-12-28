import csv
import logging
from dataclasses import dataclass
from pathlib import Path

from agents import (
    Agent,
    ModelSettings,
    RunConfig,
    RunContextWrapper,
    Runner,
    SessionSettings,
    SQLiteSession,
)
from agents.decorators import tool
from dotenv import load_dotenv

load_dotenv()
APAGADO = Path("apagado")  # si este fichero existe, no se llama al modelo
SESIONES = "sesiones.db"
RESERVA = "Hoy te contesta una persona del equipo."
MAX_TURNOS = 6
AUTOMATICOS = set()  # especialistas cuyas respuestas salen sin revisión
SOLO_LEEN = {"consultar_pedido"}  # las demás herramientas piden aprobación
DEVOLUCIONES = []  # en la tienda sería una tabla
CLIENTES = {"1001": "Alba López", "1002": "Sofía García"}  # el ID viene del inicio de sesión
CONFIG = RunConfig(
    workflow_name="Atencion Brujula",
    session_settings=SessionSettings(limit=20),
    trace_include_sensitive_data=False,
)


@dataclass(frozen=True)
class ClienteVerificado:
    nombre: str


@tool
def consultar_pedido(contexto: RunContextWrapper[ClienteVerificado], numero: str) -> str:
    """Consulta un pedido y solo devuelve sus datos a la clienta verificada."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for fila in csv.DictReader(fichero):
            if fila["pedido_id"] == numero:
                if fila["cliente"] != contexto.context.nombre:
                    return "Ese pedido no está a nombre de quien consulta."
                return f"{fila['cliente']}: {fila['estado']}, {fila['total']} €."
    return "No existe ese pedido."


@tool(needs_approval=True)
def registrar_devolucion(numero: str, motivo: str) -> str:
    """Abre la devolución de un pedido."""
    DEVOLUCIONES.append(numero)
    return f"Devolución del pedido {numero} abierta."


def especialista(nombre, cuando, instrucciones, herramientas):
    return Agent(
        name=nombre,
        handoff_description=cuando,
        instructions=instrucciones,
        model="gpt-6-luna",
        model_settings=ModelSettings(timeout=30, store=False),
        tools=herramientas,
    )


pedidos = especialista(
    "Pedidos",
    "Estado de un pedido.",
    "Consulta el pedido y contesta en dos frases.",
    [consultar_pedido],
)
devoluciones = especialista(
    "Devoluciones",
    "Cambios y devoluciones.",
    "Consulta el pedido. Si quieren devolverlo y dicen por qué, regístralo.",
    [consultar_pedido, registrar_devolucion],
)
recepcion = Agent(
    name="Recepcion",
    instructions="Pasa cada consulta al especialista que corresponda.",
    model="gpt-6-luna",
    model_settings=ModelSettings(timeout=30, store=False),
    handoffs=[pedidos, devoluciones],
)
AGENTES = [recepcion, pedidos, devoluciones]


def sesion_de(cliente_id):
    # El identificador lo da la aplicación al iniciar sesión: no es un nombre ni un teléfono.
    return SQLiteSession(f"cliente-{cliente_id}", SESIONES)


async def atender(cliente_id, mensaje, config=CONFIG):
    """Devuelve qué hacer con la respuesta (enviar, borrador...) y el texto."""
    if APAGADO.exists():
        return "reserva", RESERVA
    try:
        resultado = await Runner.run(
            recepcion,
            mensaje,
            session=sesion_de(cliente_id),
            context=ClienteVerificado(CLIENTES[cliente_id]),
            run_config=config,
            max_turns=MAX_TURNOS,
        )
    except Exception as error:
        logging.warning("reserva por %s", type(error).__name__)  # al registro
        return "reserva", RESERVA
    if resultado.interruptions:
        pendiente = resultado.interruptions[0]
        return "aprobar", f"{pendiente.name} {pendiente.arguments}"
    destino = "enviar" if resultado.last_agent.name in AUTOMATICOS else "borrador"
    return destino, resultado.final_output
