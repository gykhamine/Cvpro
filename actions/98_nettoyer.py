# 98_nettoyer.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

import argparse
import shutil
from pathlib import Path

from commun import oui, t

analyse = argparse.ArgumentParser()
analyse.add_argument("--anciens-boutons", action="store_true",
                     help="Retirer aussi les boutons remplacés par le formulaire / Also remove buttons replaced by the form")
options = analyse.parse_args()

racine = Path(__file__).resolve().parent.parent
cibles = [racine / "sorties", racine / "canal_serena"]
cibles += [p for p in racine.rglob("__pycache__") if not {".venv", "venv"} & set(p.parts)]
if options.anciens_boutons:
    for nom in ("1_informations", "2_experiences", "3_formation", "4_competences",
                "5_design", "5_apercu_modeles"):
        cibles += [racine / "actions" / f"{nom}.py", racine / "skill" / "actions" / f"{nom}.txt"]
cibles = [c for c in cibles if c.exists()]

if not cibles:
    print(t("Rien à nettoyer.", "Nothing to clean."))
    sys.exit(0)
for c in cibles:
    print(c.relative_to(racine))
if not oui(t("Supprimer ces éléments ?", "Delete these items?")):
    sys.exit(print(t("Rien n'a été supprimé.", "Nothing was deleted.")))
for c in cibles:
    shutil.rmtree(c) if c.is_dir() else c.unlink()
    print("- " + str(c.relative_to(racine)))
print(t(f"Nettoyage terminé : {len(cibles)} éléments.", f"Cleanup done: {len(cibles)} items."))
