import asyncio
import json
from pathlib import Path

from entorno import CLIENTE, bautizar

# El estado lo escribe arreglar.py junto a este fichero, no en la carpeta donde
# se ejecuta el programa.
ESTADO = Path(__file__).resolve().parent / "estado.json"


async def main():
    estado = json.loads(ESTADO.read_text(encoding="utf-8"))
    sesion = await CLIENTE.resume(CLIENTE.deserialize_session_state(estado))
    try:
        async with bautizar(sesion):
            r = await sesion.exec("grep total tienda/envio.py", timeout=30)
            print(r.stdout.decode().strip())
            r = await sesion.exec("cd tienda && python -m unittest", timeout=30)
            print(r.stderr.decode().strip())
    finally:
        await CLIENTE.delete(sesion)


asyncio.run(main())
