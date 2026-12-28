import importlib.metadata
import os

from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
modelo = elegir_modelo()
print("openai-agents:", importlib.metadata.version("openai-agents"))
print()
if os.environ.get("SERVIDOR_LOCAL_URL"):
    print("Modelo:", os.environ["SERVIDOR_LOCAL_MODELO"])
    print()
    print("Trazas: desactivadas para el servidor local")
else:
    nombre = "gpt-6-luna" if modelo is None else type(modelo).__name__
    print("Modelo:", nombre)
    print()
    print("Trazas predeterminadas: se envían a OpenAI")
