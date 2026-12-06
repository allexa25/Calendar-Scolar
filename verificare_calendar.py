import json
from datetime import date, timedelta
from pathlib import Path

def verifica_calendar(c):
    m = c["module"]
    v = {x["numar"]: x for x in c["vacante"]}
    mobil = c["vacanta_mobila"]

    if [x["numar"] for x in m] != [1, 2, 3, 4, 5]:
        raise ValueError("Module incorecte")

    if set(v) != {1, 2, 4, 5}:
        raise ValueError("Vacante fixe incorecte")

    if len(mobil) != 3:
        raise ValueError("Vacante mobile incorecte")

    def interval(a, b):
        a = date.fromisoformat(a)
        b = date.fromisoformat(b)

        if a > b:
            raise ValueError("Interval inversat")

        return a, b

    for i, x in enumerate(mobil):
        perioade = [
            interval(m[0]["inceput"], m[0]["sfarsit"]),
            interval(v[1]["inceput"], v[1]["sfarsit"]),
            interval(m[1]["inceput"], m[1]["sfarsit"]),
            interval(v[2]["inceput"], v[2]["sfarsit"]),
            interval(m[2]["inceput"], m[2]["sfarsit_optiuni"][i]),
            interval(x["inceput"], x["sfarsit"]),
            interval(m[3]["inceput_optiuni"][i], m[3]["sfarsit"]),
            interval(v[4]["inceput"], v[4]["sfarsit"]),
            interval(m[4]["inceput"], m[4]["sfarsit"]),
            interval(v[5]["inceput"], v[5]["sfarsit"])
        ]

        for j in range(len(perioade) - 1):
            diferenta = (
                perioade[j+1][0] - perioade[j][1]
            ).days

            asteptat = 3 if j == 4 else 1

            if diferenta != asteptat:
                raise ValueError("Discontinuitate calendaristica")

        a, b = perioade[5]

        if a.weekday() != 0 or (b-a).days != 6:
            raise ValueError("Vacanta mobila invalida")

        print(f"Varianta {i+1}: OK")

    print("Integritate calendar: OK")

if __name__ == "__main__":
    c = json.loads(
        Path("data/calendar.json").read_text(encoding="utf-8")
    )
    verifica_calendar(c)
