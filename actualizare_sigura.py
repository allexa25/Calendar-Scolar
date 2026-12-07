import json
import sys
import shutil
import tempfile
import subprocess
from pathlib import Path
from verificare_calendar import verifica_calendar

root = Path(__file__).resolve().parent

with tempfile.TemporaryDirectory() as tmp:
    temp = Path(tmp)
    (temp / "data").mkdir()

    for nume in [
        "actualizare.py",
        "parser_calendar.py",
        "generator_calendar.py",
        "sincronizare.py",
        "validare.py"
    ]:
        shutil.copy2(root / nume, temp / nume)

    subprocess.run(
        [sys.executable, str(temp / "sincronizare.py")],
        cwd=temp,
        check=True
    )

    fisiere = sorted((temp / "data").glob("*.json"))

    if not fisiere:
        raise RuntimeError("Nu exista date noi.")

    for fisier in fisiere:
        calendar = json.loads(
            fisier.read_text(encoding="utf-8")
        )
        verifica_calendar(calendar)

    # Pastram cel mai recent calendar disponibil.
    arhive = {}

    for director in [root / "data", temp / "data"]:
        for arhiva in director.glob("calendar_20??_20??.json"):
            calendar = json.loads(
                arhiva.read_text(encoding="utf-8")
            )
            verifica_calendar(calendar)
            arhive[calendar["an_scolar"]] = arhiva

    ultimul = max(arhive)

    shutil.copy2(
        arhive[ultimul],
        temp / "data" / "calendar.json"
    )

    print("Cel mai recent an disponibil:", ultimul)

    for fisier in fisiere:
        destinatie = root / "data" / fisier.name
        provizoriu = destinatie.with_suffix(".tmp")
        shutil.copy2(fisier, provizoriu)
        provizoriu.replace(destinatie)

    print("\nActualizare sigura: OK")
    print("Date validate si salvate.")
