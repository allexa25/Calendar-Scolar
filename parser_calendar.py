import re
from pathlib import Path
from pypdf import PdfReader

def extrage_calendar(cale_pdf):
    reader = PdfReader(cale_pdf)
    text = " ".join(
        p.extract_text() or "" for p in reader.pages
    )
    text = re.sub(r"\s+", " ", text)

    text = re.sub(
        r"Ministrul educației și cercetării,\s*"
        r"[^,]{1,80}\s+București,\s*"
        r"\d{1,2}\s+\w+\s+\d{4}\.\s*"
        r"Nr\.\s*\d+(?:\.\d+)*\.",
        " ",
        text,
        flags=re.IGNORECASE
    )


    articol = re.search(
        r"Art\.\s*2\.\s*.*?(?=Art\.\s*3\.)",
        text, re.DOTALL
    )

    if not articol:
        raise ValueError("Articolul 2 nu a fost identificat.")

    continut = articol.group()

    cursuri = re.search(
        r"a\)\s*intervale de cursuri:\s*(.*?)"
        r"b\)\s*intervale de vacanță:",
        continut, re.DOTALL
    )

    vacante = re.search(
        r"b\)\s*intervale de vacanță:\s*(.*?)"
        r"(?=\(2\))",
        continut, re.DOTALL
    )

    if not cursuri or not vacante:
        raise ValueError("Structură necunoscută.")

    module = [
        x.strip(" ;.")
        for x in cursuri.group(1).split("—")
        if x.strip()
    ]

    pauze = [
        x.strip(" ;.")
        for x in vacante.group(1).split("—")
        if x.strip()
    ]

    if len(module) != 5 or len(pauze) != 5:
        raise ValueError("Structura necesită verificare.")

    return module, pauze

if __name__ == "__main__":
    module, vacante = extrage_calendar(
        Path("data/ordin_3194_2026.pdf")
    )

    print("=== MODULE ===")
    for i, modul in enumerate(module, 1):
        print(f"{i}. {modul}")

    print("\n=== VACANȚE ===")
    for i, vacanta in enumerate(vacante, 1):
        print(f"{i}. {vacanta}")

    print("\nStructură identificată: OK")
