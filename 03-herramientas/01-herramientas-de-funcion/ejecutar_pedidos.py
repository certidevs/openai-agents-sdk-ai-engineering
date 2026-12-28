import json

from dotenv import load_dotenv
from agents import Agent, Runner

from ajustes import elegir_modelo
from pedidos import Cliente, consultar_pedido

load_dotenv()

print(consultar_pedido.name)
print(consultar_pedido.description)
esquema = consultar_pedido.params_json_schema
argumento = {
    "pedido_id": {"type": esquema["properties"]["pedido_id"]["type"]}
}
print(json.dumps(argumento, ensure_ascii=False))

agente = Agent(
    name="Devoluciones",
    instructions=(
        "Eres la atención al cliente de la tienda Brújula. "
        "Responde en español, en texto plano y en menos de 60 palabras."
    ),
    model=elegir_modelo() or "gpt-6-luna",
    tools=[consultar_pedido],
)

for pregunta in ["¿En qué estado está mi pedido 56128?", "¿Y el pedido 56266?"]:
    resultado = Runner.run_sync(agente, pregunta, context=Cliente("Sofía Marín"))
    print(resultado.final_output)
