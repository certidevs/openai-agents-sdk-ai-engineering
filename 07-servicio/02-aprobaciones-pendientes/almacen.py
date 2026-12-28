import sqlite3
from pathlib import Path

BASE = str(Path(__file__).resolve().parent / "devoluciones.db")
ESQUEMA = """
CREATE TABLE IF NOT EXISTS solicitudes (
    id TEXT PRIMARY KEY, aprobador TEXT, version TEXT, estado_sdk TEXT,
    situacion TEXT DEFAULT 'pendiente');
CREATE TABLE IF NOT EXISTS reembolsos (
    clave TEXT PRIMARY KEY, pedido TEXT, importe REAL);
"""


def conectar() -> sqlite3.Connection:
    db = sqlite3.connect(BASE, timeout=10)
    db.executescript(ESQUEMA)
    return db


def consumir(db: sqlite3.Connection, solicitud_id: str, persona: str) -> bool:
    cursor = db.execute(
        "UPDATE solicitudes SET situacion = 'usada' "
        "WHERE id = ? AND aprobador = ? AND situacion = 'pendiente'",
        (solicitud_id, persona),
    )
    db.commit()
    return cursor.rowcount == 1
