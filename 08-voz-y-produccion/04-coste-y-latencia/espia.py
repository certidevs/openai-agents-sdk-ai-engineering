import asyncio
import json

from agents import Agent, RunConfig, Runner, set_default_openai_client
from dotenv import load_dotenv
from openai import AsyncOpenAI, DefaultAsyncHttpx2Client

load_dotenv()


async def espiar(peticion):
    cuerpo = json.loads(peticion.content)
    donde = "en instructions" if cuerpo.get("instructions") else "en la entrada"
    print(f"normas {donde}, clave de caché {cuerpo.get('prompt_cache_key')}")


async def main():
    http = DefaultAsyncHttpx2Client(event_hooks={"request": [espiar]})
    set_default_openai_client(AsyncOpenAI(http_client=http))
    agente = Agent(name="A", instructions="Contesta en una frase.", model="gpt-6-luna")
    for pregunta in ["¿Abrís los domingos?", "¿Hacéis envíos a Ceuta?"]:
        await Runner.run(agente, pregunta, run_config=RunConfig(tracing_disabled=True))


asyncio.run(main())
