import json
from pathlib import Path

from agents import RunConfig, Runner
from agents.tracing import TracingProcessor, set_trace_processors

from sistema import atencion


class ProcesadorLocal(TracingProcessor):
    def __init__(self):
        self.nombre = ""
        self.tramos = []

    def on_trace_start(self, trace):
        self.nombre = trace.name

    def on_trace_end(self, trace):
        ruta = Path("traza-local.json")
        documento = {"nombre": self.nombre, "tramos": self.tramos}
        ruta.write_text(
            json.dumps(documento, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        leida = json.loads(ruta.read_text(encoding="utf-8"))
        print(f"Traza local: {leida['nombre']}")
        for tramo in leida["tramos"]:
            entrada = tramo["entrada"]
            salida = tramo["salida"]
            print(f"  {tramo['tipo']}: {tramo['nombre']} ({entrada}/{salida} tokens)")

    def on_span_start(self, span):
        pass

    def on_span_end(self, span):
        datos = span.span_data
        nombre = getattr(datos, "name", None) or getattr(datos, "agent_name", None)
        uso = getattr(datos, "usage", None) or {}
        self.tramos.append(
            {
                "tipo": datos.type,
                "nombre": nombre or datos.type,
                "entrada": uso.get("input_tokens", 0),
                "salida": uso.get("output_tokens", 0),
            }
        )

    def shutdown(self):
        pass

    def force_flush(self):
        pass


set_trace_processors([ProcesadorLocal()])
resultado = Runner.run_sync(
    atencion,
    "¿Hay Botas Aneto en talla 42?",
    max_turns=4,
    run_config=RunConfig(tracing_disabled=False),
)
entrada = sum(respuesta.usage.input_tokens for respuesta in resultado.raw_responses)
salida = sum(respuesta.usage.output_tokens for respuesta in resultado.raw_responses)
print(f"Tokens de ejecución: {entrada} entrada, {salida} salida")
print()
print("Fichero: traza-local.json")
