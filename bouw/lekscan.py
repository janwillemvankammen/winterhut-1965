#!/usr/bin/env python3
"""Zoekt namen, zaakteksten en de sleutel in alle te publiceren bestanden en de hele git-geschiedenis. Toont nooit de vondst zelf."""
import json, pathlib, re, subprocess, sys
W = pathlib.Path(__file__).resolve().parent.parent
git = lambda *a: subprocess.run(["git", *a], cwd=W, capture_output=True, check=True).stdout
z = json.loads((W/".geheim/zaak.json").read_text("utf-8"))
sleutel = (W/".geheim/sleutel.txt").read_text().strip()
teksten = []
def loop(x):
    if isinstance(x, dict): [loop(v) for v in x.values()]
    elif isinstance(x, list): [loop(v) for v in x]
    elif isinstance(x, str): teksten.append(x)
loop(z)
grap = re.findall(r"^\| [A-E] \| [^|]+ \| ([^|]+?) \|", (W/"prompt-moordpuzzel.md").read_text("utf-8"), re.M)
namen = [s["naam"] for s in z["spelers"]]
def reeksen(t, n=4):
    w = re.findall(r"\w+", t.lower()); return {" ".join(w[i:i+n]) for i in range(len(w)-n+1)}
geheim = set().union(*(reeksen(t) for t in teksten + grap))
from importlib import import_module
sys.path.insert(0, str(W/"bouw")); oef = []
teksten, bewaar = [], teksten; loop(import_module("oefenzaak").maak()); oef = teksten; teksten = bewaar
geheim -= set().union(*(reeksen(t) for t in oef))
# Vaste, spoilervrije zinnen uit het sjabloon
for t in ("De weg is dicht, de telefoon is dood.", "Misschien weet iemand dicht bij je meer."): geheim -= reeksen(t)
korte = {t for t in teksten if len(t) >= 6 and len(re.findall(r"\w+", t)) in (2, 3)} - set(oef)
algemeen = {"Jij was het.", "Wie was het?"}
fouten = []
def scan(waar, data):
    t = data.decode("utf-8", "ignore")
    if sleutel in t: fouten.append(waar + ": sleutel")
    plat = re.sub(r'"[A-Za-z0-9+/]{16,}={0,2}"', '""', t)      # versleutelde blokken overslaan
    for i, n in enumerate(namen):
        if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", plat): fouten.append(f"{waar}: naam {i+1}")
    k = len(reeksen(plat) & geheim)
    if k: fouten.append(f"{waar}: {k} tekstreeks(en)")
    k = sum(1 for x in korte - algemeen if x in plat)
    if k: fouten.append(f"{waar}: {k} korte tekst(en)")
for f in git("ls-files", "-co", "--exclude-standard", "-z").decode().split("\0"):
    if f: scan(f, (W/f).read_bytes()); scan("bestandsnaam", f.encode())
n = 0
for r in git("rev-list", "--all", "--objects").decode().splitlines():
    h = r.split()[0]; soort = git("cat-file", "-t", h).decode().strip(); n += 1
    if soort != "tree": scan(soort + " " + h[:8], git("cat-file", soort, h))
print(f"{'MISLUKT' if fouten else 'GESLAAGD'} ({n} git-objecten)"); print("\n".join(sorted(set(fouten)))); sys.exit(bool(fouten))
