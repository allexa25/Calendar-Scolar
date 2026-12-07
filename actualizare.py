import re
import requests
from io import BytesIO
from pypdf import PdfReader
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

SITE = "https://www.edu.ro/"

def cauta_ordine():
    r = requests.get(SITE, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.content, "lxml")

    pagini = set()
    documente = set()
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
            adresa = urlparse(link)

            if (
                adresa.scheme == "https"
                and adresa.hostname in ("edu.ro", "www.edu.ro")
                and adresa.path.lower().endswith(".pdf")
            ):
                documente.add(link)

    for url in sorted(documente):
        try:
            r = requests.get(url, timeout=60)
            r.raise_for_status()

            if not r.content.startswith(b"%PDF-"):
                continue

            reader = PdfReader(BytesIO(r.content))

            text = " ".join(
                p.extract_text() or ""
                for p in reader.pages
            )

            text = re.sub(r"\s+", " ", text)

            if "MONITORUL OFICIAL AL ROMÂNIEI" not in text:
                continue

            ani = re.findall(
                r"privind structura anului școlar\s+"
                r"(20\d{2})\s*[-–—]\s*(20\d{2})",
                text,
                re.IGNORECASE
            )

            for primul, ultimul in ani:
                an = int(primul)

                if int(ultimul) == an + 1:
                    ordine.add((an, url))

        except Exception as e:
            print("Document indisponibil:", url, e)

    return sorted(ordine)

if __name__ == "__main__":
    ordine = cauta_ordine()

    print("\n=== ORDINE IDENTIFICATE ===")

    for an, url in ordine:
        print(f"{an}-{an+1}: {url}")

    print("\nTotal documente:", len(ordine))
