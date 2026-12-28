import os
from pathlib import Path

from agents import Agent, RunConfig, Runner
from agents.models import get_default_model
from dotenv import load_dotenv

load_dotenv()
politica = Path("datos/politicas/devoluciones.md").read_text(encoding="utf-8")
os.environ["OPENAI_DEFAULT_MODEL"] = "gpt-6-luna"
modelo_de_la_ejecucion = "gpt-6.2-sol"

agente = Agent(
    name="Devoluciones",
    instructions=(
        'Usa solo esta política. Responde exactamente "Sí, es gratuito" '
        'o "No, tiene coste".\n\n'
        + politica
    ),
    model="gpt-6.1-terra",
)
agente_sin_modelo = Agent(
    name="Consulta general",
    instructions="Contesta en una frase.",
)

resultado = Runner.run_sync(
    agente,
    "¿El primer cambio de talla es gratuito?",
    run_config=RunConfig(model=modelo_de_la_ejecucion, tracing_disabled=True),
)
print("Por defecto:", get_default_model())
print("Agente sin modelo propio:", agente_sin_modelo.model or get_default_model())
print("Declarado en Devoluciones:", agente.model)
print("Modelo en RunConfig (prioridad 1):", modelo_de_la_ejecucion)
print("Respuesta:", resultado.final_output)
