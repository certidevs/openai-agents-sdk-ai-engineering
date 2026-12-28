from pathlib import Path

from agents.testing import ScriptedModel, assistant_message
from fastapi.testclient import TestClient

import servidor
from tienda import agente

PRUEBA = Path(__file__).resolve().parent / "prueba_sesiones.db"
PRUEBA.unlink(missing_ok=True)
servidor.BASE_SESIONES = str(PRUEBA)
agente.model = ScriptedModel(
    [[assistant_message(t)] for t in ("Hola, Ana.", "Hola, Luis.", "Sigo contigo, Ana.")]
)
web = TestClient(servidor.app)


def preguntar(token, texto):
    cabeceras = {"Authorization": f"Bearer {token}"}
    return web.post("/chat", headers=cabeceras, json={"mensaje": texto})


print("Sin credencial:", web.post("/chat", json={"mensaje": "Hola"}).status_code)
falsa = preguntar("token-inventado", "Hola")
print("Credencial falsa:", falsa.status_code, falsa.headers.get("www-authenticate"))
preguntar("token-de-ana", "Hola")
preguntar("token-de-luis", "Hola")
preguntar("token-de-ana", "¿Y mi pedido?")
for numero, llamada in enumerate(agente.model.calls, start=1):
    cantidad = len(llamada.input)
    unidad = "mensaje" if cantidad == 1 else "mensajes"
    print(f"Llamada {numero}: el modelo recibe {cantidad} {unidad}")
