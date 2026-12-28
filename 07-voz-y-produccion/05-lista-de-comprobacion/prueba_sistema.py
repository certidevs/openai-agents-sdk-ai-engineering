import asyncio
import unittest
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from agents.testing import ScriptedModel, assistant_message, function_call

import sistema

PEDIDO = {"numero": "56226", "motivo": "talla"}


def atender(cliente_id, mensaje, *pasos):
    modelo = ScriptedModel(list(pasos))
    config = replace(sistema.CONFIG, model=modelo, tracing_disabled=True)
    return asyncio.run(sistema.atender(cliente_id, mensaje, config))


class Pruebas(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        sistema.SESIONES = str(Path(carpeta.name) / "sesiones.db")
        sistema.APAGADO = Path(carpeta.name) / "apagado"

    def test_la_devolucion_espera_aprobacion(self):
        destino, _ = atender(
            "1002",
            "Devuelvo el 56226, me queda pequeño",
            [function_call("transfer_to_devoluciones", {}, call_id="t")],
            [function_call("registrar_devolucion", PEDIDO, call_id="d")],
        )
        self.assertEqual(destino, "aprobar")
        self.assertEqual(sistema.DEVOLUCIONES, [])

    def test_el_pedido_sale_como_borrador(self):
        destino, texto = atender(
            "1001",
            "¿Y el 56266?",
            [function_call("transfer_to_pedidos", {}, call_id="t")],
            [assistant_message("En preparación.")],
        )
        self.assertEqual((destino, texto), ("borrador", "En preparación."))
