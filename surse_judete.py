import json
import re
import requests
import unicodedata

from pathlib import Path
from datetime import date
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent

SURSE = {
    "Educa": ("https://educa.ro/calendar-scolar", "tr"),
    "TeoPedia": ("https://www.teopedia.ro/calendar-scolar", "li"),
}

LUNI = [
    "ianuarie", "februarie", "martie", "aprilie",
    "mai", "iunie", "iulie", "august",
    "septembrie", "octombrie", "noiembrie", "decembrie"
]

def normalizare(text):
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(
        c for c in text
        if not unicodedata.combining(c)
    )

def citeste_sursa(url, tag, an, judete, variante):
    r = requests.get(url, timeout=30)
    r.raise_for_status()

    soup = BeautifulSoup(r.content, "lxml")

    titlu = soup.title.get_text(" ", strip=True)
    titlu = re.sub(r"[–—−]", "-", titlu)

    if an not in titlu:
        raise ValueError("Anul scolar nu corespunde")

    rezultate = {}

    for element in soup.find_all(tag):
        text = normalizare(
            element.get_text(" ", strip=True)
        )

        for cod, nume in judete.items():
            nume = normalizare(nume)

            if not re.match(
                r"^" + re.escape(nume) + r"\s",
                text
            ):
                continue

            for v in variante:
                a = date.fromisoformat(v["inceput"])
                b = date.fromisoformat(v["sfarsit"])

                if a.month == b.month:
                    model = (
                        rf"\b{a.day}\s*[-–—]\s*"
                        rf"{b.day}\s+{LUNI[b.month-1]}\b"
                    )
                else:
                    model = (
                        rf"\b{a.day}\s+{LUNI[a.month-1]}"
                        rf"\s*[-–—]\s*"
                        rf"{b.day}\s+{LUNI[b.month-1]}\b"
                    )

                if re.search(model, text):
                    if cod in rezultate and rezultate[cod] != v:
                        raise ValueError(
                            f"Date contradictorii: {cod}"
                        )

                    rezultate[cod] = v

    return rezultate

if __name__ == "__main__":
    index = json.loads(
        (ROOT / "data/index.json").read_text()
    )

    an = index["ultimul_disponibil"]

    calendar = json.loads(
        (ROOT / "data" /
         f"calendar_{an.replace('-', '_')}.json").read_text()
    )

    judete = json.loads(
        (ROOT / "judete.json").read_text()
    )

    rezultate = {}

    for nume, (url, tag) in SURSE.items():
        rezultate[nume] = citeste_sursa(
            url, tag, an, judete,
            calendar["vacanta_mobila"]
        )

        print(nume, ":", len(rezultate[nume]), "/ 42")

    print("\n=== COMPARATIE ===")

    coincid = 0

    for cod, nume in judete.items():
        a = rezultate["Educa"].get(cod)
        b = rezultate["TeoPedia"].get(cod)

        if a and a == b:
            coincid += 1
        else:
            print(nume, "| Educa:", a, "| TeoPedia:", b)

    print("\nCoincid:", coincid, "/ 42")
