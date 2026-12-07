import re
import json
from pathlib import Path
from datetime import date, timedelta
from parser_calendar import extrage_calendar

LUNI = {
    nume: i for i, nume in enumerate(
        "ianuarie februarie martie aprilie mai iunie "
        "iulie august septembrie octombrie noiembrie decembrie".split(), 1
    )
}

def extrage_date(text):
    model = r"\b(\d{1,2})\s+(" + "|".join(LUNI) + r"),?\s+(\d{4})\b"
    return [
        date(int(an), LUNI[luna], int(zi))
        for zi, luna, an in re.findall(model, text.lower())
    ]

module, vacante = extrage_calendar(
    Path("data/ordin_curent.pdf")
)

calendar = {
    "versiune_schema": 1,
    "module": [],
    "vacante": [],
    "vacanta_mobila": []
}

for i, text in enumerate(module, 1):
    d = extrage_date(text)

    if i == 3:
        modul = {
            "numar": i,
            "inceput": d[0],
            "sfarsit_optiuni": d[1:]
        }
    elif i == 4:
        modul = {
            "numar": i,
            "inceput_optiuni": d[:-1],
            "sfarsit": d[-1]
        }
    else:
        if len(d) != 2:
            raise ValueError("Modul invalid")
        modul = {
            "numar": i,
            "inceput": d[0],
            "sfarsit": d[1]
        }

    calendar["module"].append(modul)

for i, text in enumerate(vacante, 1):
    if i == 3:
        continue

    d = extrage_date(text)
    if len(d) != 2:
        raise ValueError("Vacanta invalida")

    calendar["vacante"].append({
        "numar": i,
        "inceput": d[0],
        "sfarsit": d[1]
    })

finaluri = calendar["module"][2]["sfarsit_optiuni"]
inceputuri = calendar["module"][3]["inceput_optiuni"]

if len(finaluri) != 3 or len(inceputuri) != 3:
    raise ValueError("Optiuni vacanta mobila invalide")

for final, inceput in zip(finaluri, inceputuri):
    luni = final + timedelta(days=3)
    duminica = inceput - timedelta(days=1)

    if (duminica - luni).days != 6:
        raise ValueError("Interval mobil invalid")

    calendar["vacanta_mobila"].append({
        "inceput": luni,
        "sfarsit": duminica
    })

rezultat = json.dumps(
    calendar, ensure_ascii=False,
    indent=4, default=str
)

Path("data/calendar.json").write_text(
    rezultat, encoding="utf-8"
)

print(rezultat)
print("\nGenerare JSON: OK")
