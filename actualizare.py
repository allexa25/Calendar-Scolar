import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

SITE = "https://www.edu.ro/"

def cauta_ordine():
    r = requests.get(SITE, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.content, "lxml")

    pagini = set()
    ordine = set()

    for a in soup.find_all("a", href=True):
        text = a.get_text(" ", strip=True).lower()

        if "structur" in text and "școlar" in text:
            pagini.add(urljoin(SITE, a["href"]))

    for pagina in sorted(pagini):
        print("Verific:", pagina)

        r = requests.get(pagina, timeout=30)
        r.raise_for_status()
        soup = BeautifulSoup(r.content, "lxml")

        for a in soup.find_all("a", href=True):
            link = urljoin(pagina, a["href"])
            nume = link.lower()

            if (
                ".pdf" in nume
                and "ordin" in nume
                and "structur" in nume
            ):
                ordine.add(link)

    return sorted(ordine)

if __name__ == "__main__":
    ordine = cauta_ordine()

    print("\n=== ORDINE IDENTIFICATE ===")

    for ordin in ordine:
        print(ordin)

    print("\nTotal documente:", len(ordine))
