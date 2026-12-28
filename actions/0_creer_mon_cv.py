# 0_creer_mon_cv.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

import runpy

from commun import oui, t


def lancer(nom):
    runpy.run_path(f"actions/{nom}.py", run_name="__main__")


lancer("1_informations")
while oui(t("Ajouter ou modifier une expérience ?", "Add or edit an experience?")):
    lancer("2_experiences")
while oui(t("Ajouter ou modifier une formation ?", "Add or edit an education entry?")):
    lancer("3_formation")
for etape in ("4_competences", "5_design", "6_photo", "7_exporter_pdf"):
    lancer(etape)
