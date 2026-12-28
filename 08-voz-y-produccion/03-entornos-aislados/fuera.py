import asyncio
import sys
from pathlib import Path

from agents.sandbox import Manifest

SECRETO = Path("secreto.txt").resolve()  # fuera de la carpeta del entorno
PRUEBAS = {
    "leer secreto.txt": f"cat {SECRETO}",
    "variable CLAVE_TPV": 'echo "[$CLAVE_TPV]"',
    "salir a internet": "python -c 'import urllib.request as u; "
    'u.urlopen("https://pypi.org", timeout=5); print("sí")\'',
}


async def probar(sesion):
    async with sesion:
        for nombre, orden in PRUEBAS.items():
            r = await sesion.exec(orden, timeout=30)
            if r.exit_code == 0:
                visto = r.stdout.decode().strip()
            else:
                visto = "no: " + r.stderr.decode().strip().splitlines()[-1]
            print(f"  {nombre:19} {visto.replace(str(SECRETO), 'secreto.txt')}")


async def main(cual):
    print(f"cliente {cual}")
    if cual == "local":
        from agents.sandbox.sandboxes.unix_local import UnixLocalSandboxClient

        cliente = UnixLocalSandboxClient()
        sesion = await cliente.create(manifest=Manifest())
    else:
        from entorno import CLIENTE as cliente
        from entorno import crear

        sesion = await crear(Manifest())
    try:
        await probar(sesion)
    finally:
        await cliente.delete(sesion)


asyncio.run(main(sys.argv[1]))
