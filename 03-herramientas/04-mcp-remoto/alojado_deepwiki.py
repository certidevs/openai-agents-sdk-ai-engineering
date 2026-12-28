import asyncio

from agents import Agent, HostedMCPTool, Runner, set_tracing_disabled
from dotenv import load_dotenv

load_dotenv()
set_tracing_disabled(True)


async def main():
    herramienta = HostedMCPTool(
        tool_config={
            "type": "mcp",
            "server_label": "deepwiki",
            "server_url": "https://mcp.deepwiki.com/mcp",
            "require_approval": "never",
        }
    )
    agente = Agent(
        name="Devoluciones",
        instructions=(
            "Usa DeepWiki para consultar openai/openai-agents-python. "
            "Responde en español y en una sola frase."
        ),
        model="gpt-6-luna",
        tools=[herramienta],
    )
    resultado = await Runner.run(
        agente,
        "¿En qué lenguaje está escrito openai/openai-agents-python?",
    )
    for item in resultado.new_items:
        print("Item:", type(item).__name__, getattr(item.raw_item, "type", ""))
    print("Peticiones a OpenAI:", len(resultado.raw_responses))
    print("Respuesta:", resultado.final_output)
    print("Tokens:", resultado.context_wrapper.usage.total_tokens)


if __name__ == "__main__":
    asyncio.run(main())
