from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
cliente = OpenAI()
respuesta = cliente.responses.create(
    model="gpt-6-luna",
    instructions="Clasifica la urgencia. Responde solo alta o normal.",
    input="Mi pedido lleva dos días tarde y necesito respuesta hoy.",
)
print("Clasificación:", respuesta.output_text)
print("Tokens:", respuesta.usage.input_tokens, "entrada,",
      respuesta.usage.output_tokens, "salida")
