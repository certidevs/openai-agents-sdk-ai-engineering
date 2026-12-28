import subprocess
import sys
from pathlib import Path

from almacen import conectar

db = conectar()
solicitud_id = db.execute(
    "SELECT id FROM solicitudes WHERE situacion = 'pendiente' ORDER BY rowid DESC"
).fetchone()[0]
procesos = [
    subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve().parent / "aprobar.py"), solicitud_id, persona],
        stdout=subprocess.PIPE,
        text=True,
    )
    for persona in ("marta", "marta", "pablo")
]
salidas = [proceso.communicate()[0] for proceso in procesos]
print(*sorted(salidas), sep="", end="")
print("Reembolsos:", db.execute("SELECT COUNT(*) FROM reembolsos").fetchone()[0])
