from dotenv import load_dotenv
from openai import NotFoundError, OpenAI

load_dotenv()
cliente = OpenAI()
modelo = "gpt-modelo-inexistente"
print("Modelo solicitado:", modelo)
try:
    cliente.responses.create(model=modelo, input="Responde sí.")
except NotFoundError as error:
    print(type(error).__name__)
    print("HTTP:", error.status_code)
    print("Código:", error.code)
