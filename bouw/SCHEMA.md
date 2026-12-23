# Formaat van een zaakbestand (JSON, UTF-8)

Alle teksten zijn platte tekst (geen HTML/markdown). Lijsten van strings zijn alinea's.

```
{
 "titel": "Korte sfeervolle titel (startscherm, na het openen van de volledige link)",
 "inleiding": ["alinea", ...],              // startscherm, samen max. 90 woorden
 "spelers": [                                // 20 stuks, ALFABETISCH op naam
   {"id": "kleineletters", "naam": "Naam", "rol": "Rol in de hut (max. 8 woorden)",
    "intro": "Ik-vorm, max. 35 woorden"}
 ],
 "rondes": [                                 // precies 3
   {
    "titel": "Korte titel",
    "vraag": "De vraag van deze ronde",
    "inleiding": ["alinea", ...],            // voor iedereen gelijk, samen max. 80 woorden
    "aanwijzingen": {"<speler-id>": ["aanwijzing", "eventueel tweede"]},  // samen max. 60 woorden
    "onderdelen": [                          // keuzelijsten
      {"id": "sleutel", "label": "Vraag bij de lijst",
       "opties": [{"id": "sleutel", "tekst": "Tekst van de optie"}]}      // ronde 1 en 2: min. 8 opties
    ],
    "hints": ["na 5 min", "na 8 min", "na 11 min"],
    "antwoord": {"<onderdeel-id>": "<optie-id>"},
    "conclusie": ["alinea", ...]             // zichtbaar zodra deze ronde is opgelost
   }
 ],
 "ontknoping": {
   "tekst": ["alinea", ...],                 // voor te lezen slotverhaal
   "dader": {"titel": "Jij was het.", "tekst": ["alinea", ...]}  // alleen op de telefoon van de dader
 }
}
```

Ronde 1 en 2 hebben elk precies twee onderdelen. Ronde 3 heeft één onderdeel, id `dader`, met als
opties de 20 spelers (optie-id = speler-id, zelfde volgorde). Ronde 3 heeft bovendien:

- `"kenmerken": {"<speler-id>": [{"label": "Kamer", "waarde": "7"}, ...]}`: zelfde labels en
  volgorde bij iedereen;
- `"glas": "Uitleg van de afvalrace met de glazen in precies twee zinnen."`

De site toont: `conclusie` van ronde N op het wachtscherm na ronde N, `kenmerken` alleen in ronde 3.
De site voegt zelf knoppen, timers, foutmeldingen, de kop "Lees dit straks hardop voor." en de
algemene uitleg toe; die horen niet in dit bestand.
