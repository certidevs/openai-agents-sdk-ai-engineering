import csv
import json
from pathlib import Path
from threading import Lock

from agents import Agent, RunConfig, Runner, set_trace_processors
from agents.decorators import tool
from agents.tracing import TracingProcessor
from dotenv import load_dotenv

load_dotenv()


class FicheroLocal(TracingProcessor):
    def __init__(self, ruta: str):
        self.ruta = Path(ruta)
        self.ruta.write_text("", encoding="utf-8")
        self.lock = Lock()

    def guardar(self, dato: dict) -> None:
        with self.lock, self.ruta.open("a", encoding="utf-8") as fichero:
            fichero.write(json.dumps(dato, ensure_ascii=False) + "\n")

    def on_trace_start(self, traza):
        self.guardar(traza.to_json())

    def on_trace_end(self, traza):
        self.guardar({"object": "trace.end", "id": traza.trace_id})

    def on_span_start(self, span):
        pass

    def on_span_end(self, span):
        datos = span.export()
        if datos:
            self.guardar(datos)

    def on_function_tool_call_id(self, span, call_id: str):
        pass

    def force_flush(self):
        pass

    def shutdown(self):
        pass


@tool
def consultar_pedido(pedido_id: str) -> str:
    """Busca el estado de un pedido en el registro local."""
    with Path("datos/pedidos.csv").open(encoding="utf-8", newline="") as fichero:
        for pedido in csv.DictReader(fichero):
            if pedido["pedido_id"] == pedido_id:
                return f"Pedido {pedido_id}: {pedido['estado']}."
    return f"No existe el pedido {pedido_id}."


set_trace_processors([FicheroLocal("trazas-locales.jsonl")])
agente = Agent(
    name="Devoluciones",
    instructions="Consulta el estado antes de responder. No inventes datos.",
    model="gpt-6-luna",
    tools=[consultar_pedido],
)
resultado = Runner.run_sync(
    agente,
    "¿Dónde está el pedido 56233?",
    run_config=RunConfig(),
)

tramos = [
    json.loads(linea)
    for linea in Path("trazas-locales.jsonl").read_text(encoding="utf-8").splitlines()
]
print("Agente:", resultado.last_agent.name)
for tramo in sorted(
    (dato for dato in tramos if dato.get("object") == "trace.span"),
    key=lambda dato: dato["started_at"],
):
    datos = tramo["span_data"]
    if datos["type"] == "agent":
        print("Tramo:", datos["type"], datos["name"])
    elif datos["type"] == "function":
        print("Tramo:", datos["type"], datos["name"], datos.get("output"))
    elif datos["type"] == "custom" and datos.get("name") == "turn":
        uso = datos["data"]["usage"]
        print("Tokens:", uso["input_tokens"], "entrada,", uso["output_tokens"], "salida")
print("Leída desde: trazas-locales.jsonl")
print("Panel: https://platform.openai.com/traces")
print("Respuesta:", resultado.final_output)
