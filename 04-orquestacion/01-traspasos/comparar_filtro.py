from agents import Agent, RunConfig, Runner, handoff
from agents.handoffs import HandoffInputData
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
MARCADOR = "nota interna de inventario"
NOTA_USUARIO = MARCADOR + ": " + "dato de contexto " * 35
NOTA_RESPUESTA = MARCADOR + ": anotado para la conversación."
HISTORIAL = [
    {"role": "user", "content": NOTA_USUARIO},
    {"role": "assistant", "content": NOTA_RESPUESTA},
    {"role": "user", "content": "Quiero devolver el pedido 56128."},
]


def quitar_nota(datos: HandoffInputData) -> HandoffInputData:
    historial = datos.input_history
    if isinstance(historial, str):
        historial = historial.replace(NOTA_USUARIO, "").replace(NOTA_RESPUESTA, "")
    else:
        historial = tuple(item for item in historial if MARCADOR not in str(item))
    return datos.clone(input_history=historial)


def medir(filtro=None) -> int:
    especialista = Agent(
        name="Devoluciones",
        instructions="Responde brevemente sobre cambios en Brújula.",
        model=elegir_modelo() or "gpt-6-luna",
    )
    recepcion = Agent(
        name="Recepcion",
        instructions="Deriva las devoluciones a Devoluciones.",
        model=elegir_modelo() or "gpt-6-luna",
        handoffs=[handoff(especialista, input_filter=filtro)],
    )
    resultado = Runner.run_sync(
        recepcion,
        HISTORIAL,
        max_turns=4,
        run_config=RunConfig(tracing_disabled=True),
    )
    tokens = resultado.raw_responses[-1].usage.input_tokens
    return tokens


antes = medir()
despues = medir(quitar_nota)
print("Devoluciones sin filtro:", antes, "tokens de entrada")
print()
print("Devoluciones con input_filter:", despues, "tokens de entrada")
print("Diferencia:", antes - despues, "tokens")
