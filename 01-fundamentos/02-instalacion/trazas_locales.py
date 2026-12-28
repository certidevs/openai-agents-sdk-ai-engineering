import json
from pathlib import Path
from threading import Lock

from agents import Agent, Runner, set_trace_processors
from agents.tracing import TracingProcessor
from dotenv import load_dotenv

from ajustes import elegir_modelo
from herramientas import consultar_pedido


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


load_dotenv()
set_trace_processors([FicheroLocal("trazas-locales.jsonl")])
agente = Agent(
    name="Atención",
    instructions="Consulta el estado antes de responder. No inventes datos.",
    model=elegir_modelo() or "gpt-6-luna",
    tools=[consultar_pedido],
)
resultado = Runner.run_sync(agente, "¿Dónde está el pedido 56233?")
eventos = [
    json.loads(linea)
    for linea in Path("trazas-locales.jsonl").read_text(encoding="utf-8").splitlines()
]
print("Traza:", next(x["workflow_name"] for x in eventos if x.get("object") == "trace"))
for evento in sorted(
    (x for x in eventos if x.get("object") == "trace.span"),
    key=lambda x: x["started_at"],
):
    datos = evento["span_data"]
    if datos["type"] == "agent":
        print("Agente:", datos["name"])
        print()
    elif datos["type"] == "function":
        print("Herramienta:", datos["name"], "|", datos.get("output"))
        print()
    elif datos["type"] == "custom" and datos.get("name") == "turn":
        uso = datos["data"]["usage"]
        print("Turno:", uso["input_tokens"], "entrada,", uso["output_tokens"], "salida")
        print()
print("Fichero local: trazas-locales.jsonl")
print("Respuesta:", resultado.final_output)
