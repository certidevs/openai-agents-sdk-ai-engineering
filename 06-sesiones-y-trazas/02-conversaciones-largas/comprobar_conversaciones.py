"""Comprueba lo de la lección sin llamar a la API.

El historial lleva las tallas al principio y otros turnos después. Con
`ScriptedModel` se comprueba qué recibe el modelo: con el historial
completo llegan el 38 y el 36, y con `SessionSettings(limit=6)` no llegan.

    uv run python 06-sesiones-y-trazas/02-conversaciones-largas/comprobar_conversaciones.py
"""

import asyncio
import json

from agents import Agent, RunConfig, Runner, SessionSettings, SQLiteSession
from agents.testing import ScriptedModel, assistant_message

HISTORIAL = [
    {"role": "user", "content": "Calzo un 38 de calle y mi hija un 36."},
    {"role": "assistant", "content": "Anotado: 38 para ti y 36 para tu hija."},
    {"role": "user", "content": "¿Cuánto tarda un envío a Madrid?"},
    {"role": "assistant", "content": "De dos a cuatro días laborables."},
    {"role": "user", "content": "¿Puedo cambiar de talla sin coste?"},
    {"role": "assistant", "content": "Sí, dentro de los treinta días."},
    {"role": "user", "content": "¿Qué garantía tiene el frontal?"},
    {"role": "assistant", "content": "Dos años desde la compra."},
]

PREGUNTA = "¿Qué tallas de calle usamos mi hija y yo?"


async def main() -> None:
    agente = Agent(
        name="Atencion",
        instructions=(
            "Responde usando solo el historial. Si no consta un dato, di "
            "'No consta en el historial'. Contesta en una frase."
        ),
    )
    sin_trazas = RunConfig(tracing_disabled=True)

    modelo_todo = ScriptedModel([[assistant_message("Ok.")]])
    sesion_todo = SQLiteSession("prueba-todo", ":memory:")
    await sesion_todo.add_items(HISTORIAL)
    await Runner.run(
        agente.clone(model=modelo_todo),
        PREGUNTA,
        session=sesion_todo,
        run_config=sin_trazas,
    )
    entrada_todo = json.dumps(modelo_todo.last_call.input, ensure_ascii=False)
    assert "38" in entrada_todo and "36" in entrada_todo, entrada_todo
    modelo_todo.assert_complete()

    modelo_lim = ScriptedModel([[assistant_message("No consta.")]])
    sesion_lim = SQLiteSession("prueba-lim", ":memory:")
    await sesion_lim.add_items(HISTORIAL)
    await Runner.run(
        agente.clone(model=modelo_lim),
        PREGUNTA,
        session=sesion_lim,
        run_config=RunConfig(
            tracing_disabled=True, session_settings=SessionSettings(limit=6)
        ),
    )
    entrada_lim = json.dumps(modelo_lim.last_call.input, ensure_ascii=False)
    assert "38" not in entrada_lim and "36" not in entrada_lim, entrada_lim
    modelo_lim.assert_complete()

    print("Completo incluye tallas:", "38" in entrada_todo and "36" in entrada_todo)
    print("Con limit=6 incluye tallas:", "38" in entrada_lim or "36" in entrada_lim)
    print("Comprobado: limit=6 deja fuera las tallas del principio.")


if __name__ == "__main__":
    asyncio.run(main())
