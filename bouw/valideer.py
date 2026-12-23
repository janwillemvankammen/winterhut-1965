#!/usr/bin/env python3
"""Controleert de vorm van een zaakbestand. Meldt alleen plaats en soort fout, nooit inhoud."""
import json, re, sys

def woorden(x):
    if isinstance(x, list): x = " ".join(x)
    return len(x.split())

def valideer(z, aantal=20):
    f = []
    def eis(ok, tekst):
        if not ok: f.append(tekst)
    def tekstlijst(x): return isinstance(x, list) and x and all(isinstance(a, str) and a.strip() for a in x)
    sp = z["spelers"]; ids = [s["id"] for s in sp]
    eis(len(sp) == aantal and len(set(ids)) == aantal, "aantal spelers of dubbele id's")
    eis([s["naam"] for s in sp] == sorted((s["naam"] for s in sp), key=lambda n: n.replace("é", "e")), "spelers niet alfabetisch")
    eis(bool(z["titel"].strip()), "titel leeg")
    eis(tekstlijst(z["inleiding"]) and woorden(z["inleiding"]) <= 90, "inleiding leeg of te lang")
    for i, s in enumerate(sp):
        eis(re.fullmatch(r"[a-z0-9-]+", s["id"]), f"speler {i+1}: id")
        eis(0 < woorden(s["intro"]) <= 35, f"speler {i+1}: intro {woorden(s['intro'])} woorden")
        eis(0 < woorden(s["rol"]) <= 8, f"speler {i+1}: rol {woorden(s['rol'])} woorden")
    eis(len(z["rondes"]) == 3, "niet precies 3 rondes")
    alle = []
    for n, r in enumerate(z["rondes"], 1):
        eis(bool(r["titel"].strip()) and bool(r["vraag"].strip()), f"ronde {n}: titel/vraag leeg")
        eis(tekstlijst(r["inleiding"]) and woorden(r["inleiding"]) <= 80, f"ronde {n}: inleiding")
        eis(tekstlijst(r["conclusie"]), f"ronde {n}: conclusie")
        eis(tekstlijst(r["hints"]) and len(r["hints"]) == 3, f"ronde {n}: hints")
        eis(set(r["aanwijzingen"]) == set(ids), f"ronde {n}: aanwijzingen niet voor precies alle spelers")
        for i, s in enumerate(ids):
            a = r["aanwijzingen"].get(s, [])
            eis(tekstlijst(a) and len(a) <= 2, f"ronde {n} speler {i+1}: 1 of 2 aanwijzingen nodig")
            eis(woorden(a) <= 60, f"ronde {n} speler {i+1}: {woorden(a)} woorden")
            alle += a
        eis(len(r["onderdelen"]) == (1 if n == 3 else 2), f"ronde {n}: aantal onderdelen")
        eis(set(r["antwoord"]) == {o["id"] for o in r["onderdelen"]}, f"ronde {n}: antwoord-onderdelen")
        for o in r["onderdelen"]:
            oi = [p["id"] for p in o["opties"]]
            eis(len(oi) >= 8 or n == 3, f"ronde {n}: minder dan 8 opties")
            eis(len(set(oi)) == len(oi) and len({p["tekst"] for p in o["opties"]}) == len(oi), f"ronde {n}: dubbele opties")
            eis(r["antwoord"].get(o["id"]) in oi, f"ronde {n}: antwoord niet in opties")
            if n == 3: eis(o["id"] == "dader" and oi == ids, "ronde 3: opties zijn niet de spelers")
    eis(len(set(alle)) == len(alle), "dubbele aanwijzingen")
    r3 = z["rondes"][2]
    eis(set(r3["kenmerken"]) == set(ids), "kenmerken niet voor alle spelers")
    labels = {tuple(k["label"] for k in v) for v in r3["kenmerken"].values()}
    eis(len(labels) == 1, "kenmerken: labels verschillen")
    profielen = [tuple(k["waarde"] for k in v) for v in r3["kenmerken"].values()]
    eis(len(set(profielen)) == len(profielen), "kenmerken: dubbel profiel")
    eis(len(re.findall(r"[.!?](?:\s|$)", r3["glas"])) == 2, "glas: niet precies twee zinnen")
    eis(tekstlijst(z["ontknoping"]["tekst"]) and tekstlijst(z["ontknoping"]["dader"]["tekst"]), "ontknoping onvolledig")
    return f

if __name__ == "__main__":
    try:
        z = json.load(open(sys.argv[1], encoding="utf-8"))
        fouten = valideer(z, len(z["spelers"]) if "--oefen" in sys.argv else 20)
    except (KeyError, TypeError, AttributeError) as e:
        fouten = ["structuur onjuist: " + type(e).__name__]
    print("GESLAAGD" if not fouten else "MISLUKT\n" + "\n".join(fouten))
    sys.exit(bool(fouten))
