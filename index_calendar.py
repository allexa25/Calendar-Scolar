import json
import re
from pathlib import Path
from datetime import date

def genereaza_index():
    folder = Path(__file__).resolve().parent / "data"
    ani = []

    for fisier in sorted(folder.glob("calendar_*.json")):
        if not re.fullmatch(
            r"calendar_20\d{2}_20\d{2}\.json", fisier.name
        ):
            continue

        c = json.loads(fisier.read_text(encoding="utf-8"))

        ani.append({
            "an_scolar": c["an_scolar"],
            "fisier": fisier.name,
            "ordin": c["ordin"],
            "sha256": c["sha256"]
        })

    if not ani:
        raise RuntimeError("Niciun calendar disponibil.")

    azi = date.today()
    an = azi.year if azi.month >= 9 else azi.year - 1

    index = {
        "versiune_schema": 1,
        "an_curent": f"{an}-{an+1}",
        "ultimul_disponibil": ani[-1]["an_scolar"],
        "ani_disponibili": ani
    }

    destinatie = folder / "index.json"
    temporar = folder / "index.tmp"

    temporar.write_text(
        json.dumps(index, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    temporar.replace(destinatie)

    print(json.dumps(index, ensure_ascii=False, indent=4))
    print("Index calendar: OK")

if __name__ == "__main__":
    genereaza_index()
