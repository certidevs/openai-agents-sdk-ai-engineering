import os

from agents import AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled


def elegir_modelo():
    url = os.environ.get("SERVIDOR_LOCAL_URL")
    if not url:
        return None
    set_tracing_disabled(True)
    cliente = AsyncOpenAI(base_url=url, api_key="local")
    return OpenAIChatCompletionsModel(
        model=os.environ["SERVIDOR_LOCAL_MODELO"], openai_client=cliente
    )
