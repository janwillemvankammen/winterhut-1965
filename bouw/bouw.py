#!/usr/bin/env python3
"""Bouwt docs/ uit het sjabloon. De echte zaak komt er alleen versleuteld in. Toont nooit inhoud."""
import base64, hashlib, json, os, pathlib, secrets, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from crypto import gcm, sleutel as leid_af
from valideer import valideer
from oefenzaak import maak
W = pathlib.Path(__file__).resolve().parent.parent
RONDES = 150000
b64 = lambda b: base64.b64encode(b).decode()

def dicht(k, naam, antwoord, inhoud, blok):
    t = json.dumps(inhoud, ensure_ascii=False, separators=(",", ":")).encode()
    t += b" " * (-len(t) % blok)          # vaste lengtes, zodat de grootte niets verraadt
    z, n = os.urandom(16), os.urandom(12)
    return {"z": b64(z), "n": b64(n), "c": b64(gcm(leid_af(f"{k}|{naam}|{antwoord}", z, RONDES), n, t, naam.encode()))}

def pak(z, k):
    R = z["rondes"]
    antw = [("|".join(r["antwoord"][o["id"]] for o in r["onderdelen"])) for r in R]
    tekst = [" / ".join(next(p["tekst"] for p in o["opties"] if p["id"] == r["antwoord"][o["id"]]) for o in r["onderdelen"]) for r in R]
    los = [{x: v for x, v in r.items() if x not in ("antwoord", "conclusie")} for r in R]
    slot = dict(z["ontknoping"]); slot["dader"] = dict(slot["dader"], id=antw[2])
    b = {"basis": dicht(k, "basis", "", {"titel": z["titel"], "inleiding": z["inleiding"], "spelers": z["spelers"], "ronde": los[0]}, 4096),
         "ronde2": dicht(k, "ronde2", antw[0], {"conclusie": R[0]["conclusie"], "ronde": los[1]}, 4096),
         "ronde3": dicht(k, "ronde3", antw[1], {"conclusie": R[1]["conclusie"], "ronde": los[2]}, 4096),
         "einde": dicht(k, "einde", antw[2], {"conclusie": R[2]["conclusie"], "ontknoping": slot}, 4096)}
    for i in range(3): b[f"nood{i+1}"] = dicht(k, f"nood{i+1}", "", {"antwoord": antw[i], "tekst": tekst[i]}, 1024)
    return b

def main():
    data = {"rondes": RONDES, "oefen": {"sleutel": "oefenen", "blokken": None}, "zaak": {"blokken": None}}
    oef = maak(); f = valideer(oef)
    if f: sys.exit("oefenzaak MISLUKT\n" + "\n".join(f))
    data["oefen"]["blokken"] = pak(oef, "oefenen")
    geheim = W / ".geheim"; bron = geheim / "zaak.json"
    if "--alleen-oefen" in sys.argv: data["zaak"]["blokken"] = pak(oef, secrets.token_urlsafe(16))
    else:
        z = json.loads(bron.read_text("utf-8")); f = valideer(z)
        if f: sys.exit("zaak MISLUKT\n" + "\n".join(f))
        s = geheim / "sleutel.txt"
        if not s.exists(): s.write_text(secrets.token_urlsafe(16)); s.chmod(0o600)
        data["zaak"]["blokken"] = pak(z, s.read_text().strip())
    h = (W / "bouw/sjabloon.html").read_text("utf-8")
    h = h.replace("/*HELD*/", (W / "bouw/held.svg").read_text("utf-8").strip())
    h = h.replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    url = next((a[6:] for a in sys.argv if a.startswith("--url=")), None)
    if url:
        h = h.replace("<!--OG-->", f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{url}voorbeeld.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">')
    h = h.replace("<!--OG-->\n", "")
    D = W / "docs"; D.mkdir(exist_ok=True)
    (D / "index.html").write_text(h, "utf-8"); (D / ".nojekyll").write_text("")
    (D / "robots.txt").write_text("User-agent: *\nAllow: /\n")   # noindex staat in de pagina en moet leesbaar zijn
    v = hashlib.sha256(h.encode()).hexdigest()[:12]
    (D / "sw.js").write_text("""const C='winterhut-%s';
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.add(new Request('./',{cache:'reload'}))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('winterhut-')&&x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.mode!=='navigate')return;
e.respondWith((async()=>{const oud=await caches.match('./');
const net=fetch(e.request).then(r=>{if(r.ok)return r;throw 0});
if(!oud)return net;
return Promise.race([net,new Promise((_,f)=>setTimeout(f,3000))]).catch(()=>oud)})())});
""" % v)
    print("gebouwd", len(h) // 1024, "kB")
if __name__ == "__main__": main()
