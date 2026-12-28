import httpx

PREGUNTA = "Explícame con detalle todas las normas de envío."

with httpx.stream(
    "POST",
    "http://127.0.0.1:8000/chat",
    headers={"Authorization": "Bearer token-de-ana"},
    json={"mensaje": PREGUNTA},
    timeout=60,
) as respuesta:
    for numero, trozo in enumerate(respuesta.iter_text(), start=1):
        if numero == 3:
            break
print("Página cerrada tras tres trozos")
