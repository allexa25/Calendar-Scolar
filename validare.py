import re
from pypdf import PdfReader

def verifica_ordin(cale, an):
    reader = PdfReader(cale)

    text = " ".join(
        p.extract_text() or "" for p in reader.pages
    )
    text = re.sub(r"\s+", " ", text)

    if "MONITORUL OFICIAL AL ROMÂNIEI" not in text:
        raise ValueError("Publicarea oficială nu a fost confirmată.")

    if not re.search(
        rf"privind structura anului școlar\s+{an}\s*[-–]\s*{an+1}",
        text, re.IGNORECASE
    ):
        raise ValueError("Anul școlar nu corespunde.")

    titlu = re.search(
        rf"privind structura anului școlar\s+{an}\s*[-–]\s*{an+1}",
        text, re.IGNORECASE
    )

    text = text[titlu.start():]

    ordin = re.search(r"București,.*?Nr\.\s*(\d+(?:\.\d+)*)\s*\.", text)

    if not ordin:
        raise ValueError("Numărul ordinului nu a fost identificat.")

    print("Ordin oficial:", ordin.group(1))
    print("An școlar:", f"{an}-{an+1}")
    print("Validare document: OK")

    return ordin.group(1)

if __name__ == "__main__":
    verifica_ordin("data/ordin_curent.pdf", 2026)
