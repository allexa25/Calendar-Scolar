import re
import json
import hashlib
from validare import verifica_ordin
import sys
import requests
import subprocess
from pathlib import Path
from actualizare import cauta_ordine
from parser_calendar import extrage_calendar

ordine = cauta_ordine()

candidati = []

for url in ordine:
    ani = re.search(r"(20\d{2})[_-](20\d{2})", url)
    if ani:
        candidati.append((int(ani.group(1)), url))

if not candidati:
    raise RuntimeError("Niciun ordin identificat.")

for an, url in sorted(candidati):


    print("An școlar:", f"{an}-{an+1}")
    print("Sursa:", url)

    r = requests.get(url, timeout=60)
    r.raise_for_status()

    if not r.content.startswith(b"%PDF-"):
        raise ValueError("Documentul nu este PDF.")

    cale = Path("data/ordin_curent.pdf")
    cale.parent.mkdir(exist_ok=True)
    cale.write_bytes(r.content)

    numar_ordin = verifica_ordin(cale, an)
    extrage_calendar(cale)

    subprocess.run(
        [sys.executable, "generator_calendar.py"],
        check=True
    )


    fisier = Path("data/calendar.json")
    calendar = json.loads(fisier.read_text(encoding="utf-8"))

    calendar["an_scolar"] = f"{an}-{an+1}"
    calendar["ordin"] = numar_ordin
    calendar["sursa"] = url
    calendar["sha256"] = hashlib.sha256(r.content).hexdigest()

    if not calendar["module"][0]["inceput"].startswith(str(an)):
        raise ValueError("An calendaristic incorect.")

    continut = json.dumps(calendar, ensure_ascii=False, indent=4)

    arhiva = Path(f"data/calendar_{an}_{an+1}.json")
    arhiva.write_text(continut, encoding="utf-8")

    fisier.write_text(continut, encoding="utf-8")

    print("Arhivare:", arhiva)
    print("Sincronizare automată: OK")

