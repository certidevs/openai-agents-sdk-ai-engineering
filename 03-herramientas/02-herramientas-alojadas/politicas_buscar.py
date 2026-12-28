import glob

from dotenv import load_dotenv
from agents import Agent, FileSearchTool, Runner
from openai import OpenAI

from ajustes import elegir_modelo

load_dotenv()
cliente = OpenAI()

almacen = cliente.vector_stores.create(name="politicas-brujula-prueba")
subidos = []
try:
    for ruta in sorted(glob.glob("datos/politicas/*.md")):
        with open(ruta, "rb") as contenido:
            fichero = cliente.files.create(file=contenido, purpose="assistants")
        subidos.append(fichero.id)
        cliente.vector_stores.files.create_and_poll(
            vector_store_id=almacen.id, file_id=fichero.id
        )

    agente = Agent(
        name="Devoluciones",
        instructions=(
            "Eres la atención al cliente de la tienda Brújula. "
            "Responde en español, en texto plano y en menos de 60 palabras."
        ),
        model=elegir_modelo() or "gpt-6-luna",
        tools=[FileSearchTool(vector_store_ids=[almacen.id], max_num_results=3)],
    )
    resultado = Runner.run_sync(
        agente,
        "Compré una chaqueta online y la quiero devolver porque no me gusta "
        "el color. ¿Cuánto me cuesta?",
    )
    print("Respuesta:", resultado.final_output)
    print("Tokens de la ejecución:", resultado.context_wrapper.usage.total_tokens)
finally:
    try:
        cliente.vector_stores.delete(almacen.id)
    finally:
        for id_fichero in subidos:
            cliente.files.delete(id_fichero)
        print(f"Borrado: el almacén y {len(subidos)} ficheros.")
