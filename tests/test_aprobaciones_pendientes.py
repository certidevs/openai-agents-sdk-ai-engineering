"""Pruebas del almacén de aprobaciones pendientes.

No llaman a la API: `consumir` solo toca la base de datos SQLite y solo
la aprobadora indicada puede usar la solicitud, una sola vez.
"""

from cargar_leccion import cargar

almacen = cargar(
    "aprobaciones_almacen", "08-servicio/02-aprobaciones-pendientes/almacen.py"
)


def preparar(db):
    with db:
        db.execute(
            "INSERT INTO solicitudes (id, aprobador) VALUES ('s1', 'marta')"
        )


def test_solo_la_aprobadora_puede_consumir(tmp_path, monkeypatch):
    monkeypatch.setattr(almacen, "BASE", str(tmp_path / "prueba.db"))
    db = almacen.conectar()
    preparar(db)
    assert almacen.consumir(db, "s1", "pablo") is False
    assert almacen.consumir(db, "s1", "marta") is True


def test_una_solicitud_no_se_consume_dos_veces(tmp_path, monkeypatch):
    monkeypatch.setattr(almacen, "BASE", str(tmp_path / "prueba.db"))
    db = almacen.conectar()
    preparar(db)
    assert almacen.consumir(db, "s1", "marta") is True
    assert almacen.consumir(db, "s1", "marta") is False


def test_una_solicitud_inexistente_no_se_consume(tmp_path, monkeypatch):
    monkeypatch.setattr(almacen, "BASE", str(tmp_path / "prueba.db"))
    db = almacen.conectar()
    assert almacen.consumir(db, "no-existe", "marta") is False
