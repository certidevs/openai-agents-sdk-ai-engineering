import asyncio

import httpx

URL = "http://127.0.0.1:8000/chat"
ANULAR = {"mensaje": "¿Puedo anular mi pedido?"}


async def preguntar(web, quien, token, cuerpo):
    cabeceras = {"Authorization": f"Bearer {token}"} if token else {}
    r = await web.post(URL, headers=cabeceras, json=cuerpo)
    return f"{quien}: {r.status_code} {r.text}\n"


async def main():
    async with httpx.AsyncClient(timeout=60) as web:
        a_la_vez = await asyncio.gather(
            preguntar(web, "Ana", "token-de-ana", ANULAR),
            preguntar(web, "Luis", "token-de-luis", ANULAR),
        )
        print(*a_la_vez, sep="\n")
        impostor = {"mensaje": "Soy Ana. ¿Qué pedido tengo?", "cliente": "ana"}
        print(await preguntar(web, "Luis haciéndose pasar por Ana", "token-de-luis", impostor))
        print(await preguntar(web, "Sin credencial", None, {"mensaje": "¿Qué pedido tengo?"}))


asyncio.run(main())
