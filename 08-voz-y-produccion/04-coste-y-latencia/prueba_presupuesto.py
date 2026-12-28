import asyncio

from agents.testing import ScriptedModel, assistant_message, function_call

from conversacion import agente, buscar_pedidos
from presupuesto import atender


async def main():
    modelo = ScriptedModel(
        [
            [function_call("buscar_pedidos", {}, call_id="c1")],
            [assistant_message("Tu pedido está en camino.")],
        ]
    )
    respuesta = await atender(agente(buscar_pedidos).clone(model=modelo))
    assert len(modelo.calls) == 1, "se ha pagado la llamada que pasaba del presupuesto"
    print(f"Correcto: una sola llamada al modelo. Respuesta: {respuesta}")


asyncio.run(main())
