"""Onzinzaak om de site mee te testen. Bevat niets uit de echte zaak."""
NAMEN = "Appie Appelflap,Bram Borrelnoot,Cleo Croissant,Dirk Dadel,Els Eierkoek,Flip Frikandel,Gijs Gehaktbal,Hanna Hagelslag,Igor IJslolly,Jopie Jus,Karel Knakworst,Loes Loempia,Mo Mosterd,Nel Nootmuskaat,Otto Oliebol,Pien Pannenkoek,Quinten Quiche,Rie Roomsoes,Sjors Stamppot,Tina Tompouce".split(",")
ZIN = ["Ik zag de keukenklok, maar iemand had er een pannenlap overheen gehangen.", "Er lag een spoor van poedersuiker dat ophield bij een dichte deur.",
 "De kat keek schuldig. De kat kijkt altijd schuldig.", "Iemand neuriede vals en rook naar kaneel.", "In mijn jaszak vond ik een bonnetje voor elf servetten."]
VUL = " Dit is een lange oefenaanwijzing, zodat je kunt zien of een volle bladzijde prettig leest bij weinig licht. Vraag gerust aan je buren of zij ook iets over kruimels weten."
def lijst(s): return [{"id": f"o{i}", "tekst": t} for i, t in enumerate(s.split("|"))]
def maak():
    sp = [{"id": n.split()[0].lower(), "naam": n, "rol": "Oefengast nummer " + str(i + 1),
           "intro": f"Goedenavond, ik ben {n}. Ik kwam voor de gezelligheid en bleef voor het toetje. Over de verdwenen kerstkrans weet ik niets, al kijkt iedereen toevallig wel naar mijn mouwen."} for i, n in enumerate(NAMEN)]
    ids = [s["id"] for s in sp]
    def aanw(r): return {s: [f"Oefenaanwijzing {r}.{i+1}. " + ZIN[(i + r) % 5] + (VUL if i % 4 == 0 else "")] + ([f"En nog iets, nummer {i+1}: " + ZIN[(i + r + 2) % 5]] if i % 3 == 0 else []) for i, s in enumerate(ids)}
    hints = ["Oefenhint 1: kijk eens naar de kruimels.", "Oefenhint 2: het antwoord staat bovenaan in de blauwe balk.", "Oefenhint 3: echt, bovenaan."]
    r = [{"titel": "De lege schaal", "vraag": "Waar en hoe laat verdween de kerstkrans?", "inleiding": ["De schaal was vol. Daarna was de schaal leeg."],
          "aanwijzingen": aanw(1), "onderdelen": [{"id": "plaats", "label": "Waar gebeurde het?", "opties": lijst("In de bezemkast|Onder de tafel|In de badkuip|Op het dak|Achter de bank|In de kelder|Naast de kerstboom|In de voorraadkast")},
          {"id": "tijd", "label": "Hoe laat gebeurde het?", "opties": lijst("19.00 uur|19.30 uur|20.00 uur|20.30 uur|21.00 uur|21.30 uur|22.00 uur|22.30 uur")}],
          "hints": hints, "antwoord": {"plaats": "o2", "tijd": "o5"}, "conclusie": ["In de badkuip lagen kruimels, en om 21.30 uur was het water al koud."]},
         {"titel": "Het bestek", "vraag": "Waarmee werd de krans gegeten, en waarom?", "inleiding": ["Er mist iets uit de besteklade."],
          "aanwijzingen": aanw(2), "onderdelen": [{"id": "wapen", "label": "Waarmee?", "opties": lijst("Een taartschep|Een vork|Een soeplepel|Een ijstang|Twee breinaalden|Een schoenlepel|Blote handen|Een vergiet")},
          {"id": "motief", "label": "Waarom?", "opties": lijst("Honger|Verveling|Een weddenschap|Jaloezie op de bakker|Een vergissing|Heimwee|Een recensie|Principes")}],
          "hints": hints, "antwoord": {"wapen": "o5", "motief": "o2"}, "conclusie": ["Een schoenlepel, vanwege een weddenschap. Niemand is trots."]},
         {"titel": "De laatste kruimel", "vraag": "Wie at de kerstkrans op?", "inleiding": ["Iedereen staat op, met een glas in de hand."],
          "aanwijzingen": aanw(3), "onderdelen": [{"id": "dader", "label": "Wie was het?", "opties": [{"id": s["id"], "tekst": s["naam"]} for s in sp]}],
          "hints": hints, "antwoord": {"dader": "otto"}, "conclusie": ["Alle kruimels wijzen dezelfde kant op."],
          "kenmerken": {s: [{"label": "Servet", "waarde": ["rood", "blauw", "geruit"][i % 3]}, {"label": "Stoel", "waarde": str(i + 1)}, {"label": "Toetje", "waarde": ["vla", "ijs"][i % 2]}] for i, s in enumerate(ids)},
          "glas": "Houd allemaal een glas omhoog en laat het zakken zodra een kenmerk niet bij jou past. Het laatste glas in de lucht wijst de dader aan."}]
    return {"titel": "De verdwenen kerstkrans", "inleiding": ["Dit is een oefenzaak met onzin en zichtbare antwoorden.", "Kies Otto Oliebol als je ook het scherm van de dader wilt zien."], "spelers": sp, "rondes": r,
            "ontknoping": {"tekst": ["Om 21.30 uur sloop Otto Oliebol naar de badkuip, met de krans onder de arm en een schoenlepel in de hand.", "De weddenschap was gewonnen. De avond was verloren."],
                           "dader": {"titel": "Jij was het.", "tekst": ["Je at een hele kerstkrans met een schoenlepel. Dit is het scherm dat alleen de dader ziet."]}}}
