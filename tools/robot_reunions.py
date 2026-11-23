#!/usr/bin/env python3
"""Robot GitHub de Lampe : lit wol.jw.org et range le programme dans data/reunions.json.

Usage : python3 tools/robot_reunions.py nouveau.json
- nouveau.json : sortie de tools/maj_reunions.py
- data/reunions.json : fusion (une semaine déjà rangée n'est jamais effacée,
  ses champs sont seulement complétés ou remplacés par les plus récents).
La tâche planifiée de Claude lit ensuite ce fichier au lieu d'ouvrir wol.jw.org.
"""
import json
import os
import sys

DEST = os.path.join(os.path.dirname(__file__), "..", "data", "reunions.json")

neuf = json.load(open(sys.argv[1], encoding="utf-8"))
try:
    ancien = json.load(open(DEST, encoding="utf-8"))
except (FileNotFoundError, ValueError):
    ancien = {"maj": "", "source": "wol.jw.org", "w": {}}

w = ancien.get("w", {})
change = 0
for k, v in neuf.get("w", {}).items():
    avant = json.dumps(w.get(k), sort_keys=True)
    w[k] = {**w.get(k, {}), **v}
    if json.dumps(w[k], sort_keys=True) != avant:
        change += 1


def cle(k):
    y, s = k.split("-")
    return int(y), int(s)


sortie = {
    "maj": neuf.get("maj") if (change or not ancien.get("maj")) else ancien["maj"],
    "source": "wol.jw.org",
    "w": {k: w[k] for k in sorted(w, key=cle)},
    "erreurs": neuf.get("erreurs", []),
}
os.makedirs(os.path.dirname(DEST), exist_ok=True)
with open(DEST, "w", encoding="utf-8") as f:
    json.dump(sortie, f, ensure_ascii=False, indent=1)
    f.write("\n")
print(f"{change} semaine(s) ajoutée(s) ou complétée(s), {len(neuf.get('erreurs', []))} erreur(s).")
if not neuf.get("w") and neuf.get("erreurs"):
    sys.exit("Aucune semaine lue : " + neuf["erreurs"][0])
