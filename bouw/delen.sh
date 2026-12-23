#!/bin/sh
# Maakt delen/ (niet in git): QR-code en WhatsApp-bericht. Gebruik: sh bouw/delen.sh <basisadres>
cd "$(dirname "$0")/.." && mkdir -p delen
printf '%s#%s\n' "$1" "$(cat .geheim/sleutel.txt)" > .geheim/link.txt
swift bouw/qr.swift .geheim/link.txt delen/qr-winterhut
cat > delen/whatsapp.txt <<T
Winterhut 1965 ❄️🕯️

Zaterdagavond lossen we tijdens het kerstdiner samen een moord op. Neem je telefoon mee, opgeladen graag.

Open deze link en kies je eigen naam:
$(cat .geheim/link.txt)

Druk nog niet op 'Start ronde', dat doen we samen aan tafel. En houd je dossier voor jezelf tot het zover is.
T
