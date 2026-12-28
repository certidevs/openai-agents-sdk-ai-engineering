from dotenv import load_dotenv
import pandas as pd
from agents import Agent, CodeInterpreterTool, Runner
from openai import OpenAI

from ajustes import elegir_modelo

load_dotenv()
cliente = OpenAI()

with open("datos/productos.csv", "rb") as contenido:
    fichero = cliente.files.create(file=contenido, purpose="user_data")
try:
    herramienta = CodeInterpreterTool(tool_config={
        "type": "code_interpreter",
        "container": {"type": "auto", "file_ids": [fichero.id]},
    })
    agente = Agent(
        name="Devoluciones",
        instructions=(
            "Eres la atención al cliente de la tienda Brújula. "
            "Responde en español, en texto plano y en menos de 60 palabras."
        ),
        model=elegir_modelo() or "gpt-6-luna",
        tools=[herramienta],
    )
    resultado = Runner.run_sync(
        agente,
        "¿Cuántos productos hay en cada categoría del catálogo? "
        "¿Cuál es el más caro? Usa el fichero del catálogo.",
    )
    print("Respuesta:", resultado.final_output)
    print("Tokens de la ejecución:", resultado.context_wrapper.usage.total_tokens)

    productos = pd.read_csv("datos/productos.csv")
    print("Comprobado en local:")
    print(productos["categoria"].value_counts().sort_index().to_string())
    print("Más caro:", productos.loc[productos["precio"].idxmax(), "producto"])
finally:
    cliente.files.delete(fichero.id)
    print("Borrado: el fichero subido.")
