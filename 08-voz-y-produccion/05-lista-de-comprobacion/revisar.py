import asyncio
import json
import logging
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from agents import set_trace_processors
from agents.testing import ScriptedModel, assistant_message, function_call
from agents.tracing import TracingProcessor

import sistema

# En este repositorio se ejecuta desde la raíz: las pruebas del proyecto están
# junto a este fichero.
AQUI = Path(__file__).resolve().parent

logging.disable()  # las reservas que se provocan aquí no son errores


class Apuntador(TracingProcessor):
    """Guarda las trazas en memoria en lugar de enviarlas."""

    def __init__(self):
        self.tramos = []

    def on_span_end(self, span):
        self.tramos.append(json.dumps(span.export(), ensure_ascii=False))

    def on_span_start(self, span): pass
    def on_trace_start(self, trace): pass
    def on_trace_end(self, trace): pass
    def shutdown(self): pass
    def force_flush(self): pass


apuntador = Apuntador()
set_trace_processors([apuntador])


def guion(*pasos):
    modelo = ScriptedModel(list(pasos))
    return modelo, replace(sistema.CONFIG, model=modelo)


def llama(nombre, argumentos=None, numero=0):
    return [function_call(nombre, argumentos or {}, call_id=f"c{numero}")]


async def limites():
    if any(a.model_settings.timeout is None for a in sistema.AGENTES):
        return "un agente espera al modelo sin tiempo máximo"
    vueltas = [llama("consultar_pedido", {"numero": "1"}, n) for n in range(1, 30)]
    modelo, config = guion(llama("transfer_to_pedidos"), *vueltas)
    await sistema.atender("1001", "¿Y mi pedido?", config)
    if len(modelo.calls) > sistema.MAX_TURNOS:
        return f"en bucle hace {len(modelo.calls)} llamadas"


async def reserva():
    _, config = guion(RuntimeError("la API no responde"))
    destino, _ = await sistema.atender("1001", "¿Y mi pedido?", config)
    if destino != "reserva":
        return "el fallo del modelo llega al cliente"


async def aprobaciones():
    for agente in sistema.AGENTES:
        for herramienta in agente.tools:
            escribe = herramienta.name not in sistema.SOLO_LEEN
            if escribe and not getattr(herramienta, "needs_approval", False):
                return f"{herramienta.name} escribe sin aprobación"


async def sesiones():
    _, config = guion(llama("transfer_to_pedidos"), [assistant_message("Vale.")])
    await sistema.atender("1001", "Mi código es ALBA-7", config)
    historial = await sistema.sesion_de("1002").get_items()
    if "ALBA-7" in json.dumps(historial, ensure_ascii=False):
        return "Sofía ve lo que escribió Alba"


async def trazas():
    apuntador.tramos.clear()
    _, config = guion(
        llama("transfer_to_pedidos"),
        llama("consultar_pedido", {"numero": "56266"}, 1),
        [assistant_message("Vale.")],
    )
    await sistema.atender("1001", "¿Y el 56266?", config)
    if any("Alba López" in tramo for tramo in apuntador.tramos):
        return "el nombre de la clienta sale en las trazas"
    if any(agente.model_settings.store is not False for agente in sistema.AGENTES):
        return "la Responses API puede guardar objetos de respuesta"


async def pruebas():
    orden = [sys.executable, "-m", "unittest", "discover", "-s", str(AQUI), "-p", "prueba*.py"]
    hecho = subprocess.run(orden, capture_output=True, text=True)
    if "Ran 0 tests" in hecho.stderr:
        return "no hay pruebas"
    if hecho.returncode:
        return "las pruebas fallan"


async def apagado():
    sistema.APAGADO.touch()
    try:
        modelo, config = guion([assistant_message("Hola.")])
        destino, _ = await sistema.atender("1001", "Hola", config)
    finally:
        sistema.APAGADO.unlink(missing_ok=True)
    if destino != "reserva" or modelo.calls:
        return "apagado, sigue llamando al modelo"


CHEQUEOS = {
    "límites de turnos y de tiempo": limites,
    "respuesta de reserva": reserva,
    "escrituras con aprobación": aprobaciones,
    "una sesión por cliente": sesiones,
    "trazas y respuestas sin datos del cliente": trazas,
    "pruebas del proyecto": pruebas,
    "apagado sin desplegar": apagado,
}


async def main():
    faltan = 0
    with TemporaryDirectory() as carpeta:
        sistema.SESIONES = str(Path(carpeta) / "sesiones.db")
        sistema.APAGADO = Path(carpeta) / "apagado"
        for nombre, chequeo in CHEQUEOS.items():
            try:
                falta = await chequeo()
            except Exception as error:
                falta = f"la comprobación falla con {type(error).__name__}"
            faltan += bool(falta)
            print(f"{nombre:43}{'FALTA: ' + falta if falta else 'bien'}")
    print(f"Puntos sin resolver: {faltan}")
    sys.exit(1 if faltan else 0)


asyncio.run(main())
