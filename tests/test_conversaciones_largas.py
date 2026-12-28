"""Prueba de la comprobación de conversaciones largas.

Ejecuta `comprobar_conversaciones.main` con un modelo simulado: el
historial completo incluye las tallas y con `limit=6` no llegan.
"""

import asyncio

from cargar_leccion import cargar

comprobar = cargar(
    "conversaciones_comprobar",
    "06-sesiones-y-trazas/02-conversaciones-largas/comprobar_conversaciones.py",
)


def test_limit_deja_fuera_las_tallas():
    asyncio.run(comprobar.main())
