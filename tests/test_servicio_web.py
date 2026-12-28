"""Pruebas de la identificación de clientes del servicio web.

No llaman a la API: `identificar` decide solo con la credencial y
`CUENTAS` separa los pedidos de Ana y de Luis. Se necesita `datos/`,
que descarga el flujo con `datos/descargar.py`, como en `test_tienda.py`.
"""

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from cargar_leccion import cargar

tienda = cargar("servicio_tienda", "08-servicio/01-servicio-web/tienda.py", con_vecinos=True)
servidor = cargar("servicio_web", "08-servicio/01-servicio-web/servidor.py", con_vecinos=True)


def credencial(token: str) -> HTTPAuthorizationCredentials:
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


def test_una_credencial_conocida_da_su_cliente():
    assert servidor.identificar(credencial("token-de-ana")).id == "ana"
    assert servidor.identificar(credencial("token-de-luis")).id == "luis"


def test_una_credencial_desconocida_da_401():
    with pytest.raises(HTTPException) as error:
        servidor.identificar(credencial("token-inventado"))
    assert error.value.status_code == 401
    assert error.value.headers == {"WWW-Authenticate": "Bearer"}


def test_cada_cliente_tiene_sus_pedidos():
    assert tienda.CUENTAS["token-de-ana"].pedidos != tienda.CUENTAS[
        "token-de-luis"
    ].pedidos
