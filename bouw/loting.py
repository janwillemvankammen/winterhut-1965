#!/usr/bin/env python3
"""Loot eenmalig de dader, cryptografisch willekeurig. Toont het resultaat nooit."""
import json, pathlib, re, secrets, sys
wortel = pathlib.Path(__file__).resolve().parent.parent
doel = wortel / ".geheim" / "dader.json"
if doel.exists():
    sys.exit("Er is al geloot; opnieuw loten is niet toegestaan.")
namen = re.findall(r"^\| [A-E] \| ([^|]+?) \|", (wortel / "prompt-moordpuzzel.md").read_text("utf-8"), re.M)
if len(namen) != 20 or len(set(namen)) != 20:
    sys.exit("Spelerslijst onjuist.")
doel.write_text(json.dumps({"dader": secrets.choice(namen)}, ensure_ascii=False), "utf-8")
print("Geloot uit 20 namen.")
