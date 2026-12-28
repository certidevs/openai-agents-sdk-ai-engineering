import asyncio

from agents import Agent, Runner, set_tracing_disabled
from agents.mcp import MCPServerStreamableHttp
from dotenv import load_dotenv

from ajustes import elegir_modelo

load_dotenv()
set_tracing_disabled(True)


async def main():
    async with MCPServerStreamableHttp(
        name="DeepWiki",
        params={"url": "https://mcp.deepwiki.com/mcp", "timeout": 20},
        client_session_timeout_seconds=20,
    ) as servidor:
        agente = Agent(
            name="Devoluciones",
            instructions=(
                "Usa DeepWiki para consultar openai/openai-agents-python. "
                "Responde en español y en una sola frase."
            ),
            model=elegir_modelo() or "gpt-6-luna",
            mcp_servers=[servidor],
        )
        resultado = await Runner.run(
            agente,
            "¿En qué lenguaje está escrito openai/openai-agents-python?",
        )
    for item in resultado.new_items:
        if type(item).__name__ == "ToolCallItem":
            print("Llamada:", item.raw_item.name, item.raw_item.arguments)
    print("Peticiones a OpenAI:", len(resultado.raw_responses))
    print("Respuesta:", resultado.final_output)
    print("Tokens:", resultado.context_wrapper.usage.total_tokens)


if __name__ == "__main__":
    asyncio.run(main())
