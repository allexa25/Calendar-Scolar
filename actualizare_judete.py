import json
from pathlib import Path
from collections import Counter
from surse_judete import SURSE, citeste_sursa

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

judete = json.loads(
    (ROOT / "judete.json").read_text()
)

index = json.loads(
    (DATA / "index.json").read_text()
)

for intrare in index["ani_disponibili"]:
    an = intrare["an_scolar"]

    print("\n=== AN SCOLAR:", an, "===")

    calendar = json.loads(
        (DATA / intrare["fisier"]).read_text()
    )

    variante = calendar["vacanta_mobila"]

    rezultate = {}

    for nume, (url, tag) in SURSE.items():
        try:
            rezultate[nume] = citeste_sursa(
                url, tag, an, judete, variante
            )
            print(nume, ":", len(rezultate[nume]))
        except Exception as e:
            print(nume, "indisponibil:", e)
            rezultate[nume] = {}

    acceptate = {}
    neconfirmate = []

    for cod, nume in judete.items():
        a = rezultate["Educa"].get(cod)
        b = rezultate["TeoPedia"].get(cod)

        if a is not None and a == b:
            acceptate[cod] = {
                "nume": nume,
                **a,
                "acceptat": True,
                "confirmat": False,
                "verificare": "comparatie_doua_publicatii",
                "surse": [
                    SURSE["Educa"][0],
                    SURSE["TeoPedia"][0]
                ]
            }
        else:
            neconfirmate.append(nume)

    print("\nAcceptate automat:", len(acceptate))
    print("Necesita verificare:", len(neconfirmate))

    for nume in neconfirmate:
        print(" -", nume)


    destinatie = DATA / f"judete_{an.replace('-', '_')}.json"

    existente = {}

    if destinatie.exists():
        vechi = json.loads(destinatie.read_text())

        if vechi["an_scolar"] != an:
            raise ValueError("An scolar incompatibil")

        existente = vechi["judete"]

    finale = {}

    for cod, nume in judete.items():
        vechi = existente.get(cod)
        nou = acceptate.get(cod)

        valid = vechi and any(
            vechi.get("inceput") == v["inceput"]
            and vechi.get("sfarsit") == v["sfarsit"]
            for v in variante
        )

        if valid and vechi.get("acceptat"):
            finale[cod] = vechi

            if nou and nou["inceput"] != vechi["inceput"]:
                print("CONFLICT:", nume)
        elif nou:
            finale[cod] = nou
        else:
            finale[cod] = {
                "nume": nume,
                "inceput": None,
                "sfarsit": None,
                "acceptat": False,
                "confirmat": False
            }

    document = {
        "versiune_schema": 1,
        "an_scolar": an,
        "judete": finale
    }

    assert len(finale) == 42

    total = sum(
        j["acceptat"] for j in finale.values()
    )

    if destinatie.exists() and finale == existente:
        print("Date neschimbate. Fisierul ramane intact.")
        print("Disponibile:", total, "/ 42")
    elif total > 0:
        temporar = destinatie.with_suffix(".tmp")

        temporar.write_text(
            json.dumps(
                document,
                ensure_ascii=False,
                indent=4
            ) + "\n",
            encoding="utf-8"
        )

        temporar.replace(destinatie)

        print("Salvate:", total, "/ 42")
    else:
        print("Nicio perioada valida. Nu se publica.")

    print("\nDistributie:")

    for start, n in sorted(Counter(
        j["inceput"] for j in finale.values() if j["acceptat"]
    ).items()):
        print(start, ":", n)

print("\nACTUALIZARE FINALIZATA.")
