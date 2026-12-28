# 0_creer_mon_cv.py — COMPÉTENCE
import runpy
import sys
sys.path.insert(0, ".")

from clients import garder, tous
from commun import charger, choisir, enregistrer, etape, t
from cvpro.donnees import vide

fiches = tous()
if fiches:
    garder(charger())
    noms = list(fiches)
    n = choisir("Client", [t("Garder le CV actuel", "Keep the current CV"), t("Nouveau client", "New client")] + noms, 0)
    if n:
        enregistrer(vide() if n == 1 else fiches[noms[n - 2]])
for script in ("1_informations", "2_experiences", "3_formation", "4_competences", "5_design", "6_photo"):
    etape(script[2:].capitalize())
    runpy.run_path(f"actions/{script}.py")
    etape(script[2:].capitalize(), "fait")
garder(charger())
runpy.run_path("actions/7_exporter_pdf.py")
