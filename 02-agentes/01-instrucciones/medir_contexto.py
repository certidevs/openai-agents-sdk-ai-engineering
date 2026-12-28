from agents import Agent, RunConfig, Runner

from instrucciones import POLITICA, contexto, pregunta


PRECIO_ENTRADA = 0.10
BASE = f"Eres Devoluciones de Brújula. Usa esta política:\n{POLITICA}"
CON_NOMBRE = BASE + f"\nCliente: {contexto.cliente.nombre}."
CON_DIA = CON_NOMBRE + "\n¿Es fin de semana? No."
CON_FICHA = CON_DIA + f"\nFicha: {contexto.cliente}."
PROMPTS = [BASE, CON_NOMBRE, CON_DIA, CON_FICHA]


def tokens(prompt: str) -> int:
    agente = Agent(name="Devoluciones", instructions=prompt, model="gpt-6-luna")
    resultado = Runner.run_sync(
        agente,
        pregunta,
        run_config=RunConfig(tracing_disabled=True),
    )
    return resultado.raw_responses[0].usage.input_tokens


medidas = [tokens(prompt) for prompt in PROMPTS]
for nombre, anterior, actual in zip(
    ["Nombre", "Día", "Ficha completa"], medidas, medidas[1:]
):
    extra = actual - anterior
    coste = extra * PRECIO_ENTRADA / 1_000_000
    print(f"{nombre}: +{extra} tokens, {coste:.8f} $ por petición")
