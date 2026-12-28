from dotenv import load_dotenv
from agents import Agent, Runner, WebSearchTool

from ajustes import elegir_modelo

load_dotenv()

agente = Agent(
    name="Devoluciones",
    instructions=(
        "Eres la atención al cliente de la tienda Brújula. "
        "Responde en español, en texto plano y en menos de 60 palabras."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[WebSearchTool(filters={"allowed_domains": ["boe.es"]})],
)

resultado = Runner.run_sync(
    agente,
    "¿Cuántos días tiene un cliente para devolver una compra online "
    "según la ley de consumidores en España?",
)
for elemento in resultado.new_items:
    if type(elemento).__name__ == "ToolCallItem":
        print("Búsqueda:", elemento.raw_item.action.query)
print("Respuesta:", resultado.final_output)
print("Tokens de la ejecución:", resultado.context_wrapper.usage.total_tokens)
