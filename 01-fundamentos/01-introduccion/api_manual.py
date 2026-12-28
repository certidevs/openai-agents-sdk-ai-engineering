import json

from dotenv import load_dotenv
from openai import OpenAI

from datos_tienda import consultar_estado

load_dotenv()
MODELO = "gpt-6-luna"
HERRAMIENTAS = [{
    "type": "function",
    "name": "consultar_pedido",
    "description": "Lee el estado de un pedido de Brújula.",
    "parameters": {
        "type": "object",
        "properties": {"pedido_id": {"type": "string"}},
        "required": ["pedido_id"],
        "additionalProperties": False,
    },
    "strict": True,
}]
INSTRUCCIONES = "Consulta el pedido antes de decir su estado."
cliente = OpenAI()
respuesta = cliente.responses.create(
    model=MODELO,
    instructions=INSTRUCCIONES,
    input="¿Dónde está el pedido 56233?",
    tools=HERRAMIENTAS,
    tool_choice="required",
)
turno = 1
while True:
    uso = respuesta.usage
    print("Turno", turno, "|", uso.input_tokens, "entrada,", uso.output_tokens, "salida")
    llamadas = [item for item in respuesta.output if item.type == "function_call"]
    if not llamadas:
        break
    salidas = []
    for llamada in llamadas:
        argumentos = json.loads(llamada.arguments)
        dato = consultar_estado(argumentos["pedido_id"])
        print("Herramienta consultar_pedido:", dato)
        salidas.append({
            "type": "function_call_output",
            "call_id": llamada.call_id,
            "output": dato,
        })
    respuesta = cliente.responses.create(
        model=MODELO,
        instructions=INSTRUCCIONES,
        previous_response_id=respuesta.id,
        input=salidas,
        tools=HERRAMIENTAS,
    )
    turno += 1
print("Respuesta final:", respuesta.output_text)
