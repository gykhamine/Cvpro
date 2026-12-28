# 0_creer_mon_cv.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

import runpy

from commun import etape, montrer_modeles, t

ETAPES = (("1_informations", "Informations", "Details"), ("2_experiences", "Expériences", "Experience"),
          ("3_formation", "Formation", "Education"), ("4_competences", "Compétences", "Skills"),
          ("5_design", "Modèle", "Template"), ("6_photo", "Photo", "Photo"),
          ("7_exporter_pdf", "PDF", "PDF"))

for fichier, fr, en in ETAPES:
    nom = t(fr, en)
    etape(nom)
    try:
        runpy.run_path(f"actions/{fichier}.py", run_name="__main__")
    except (Exception, SystemExit) as erreur:
        etape(nom, "echec")
        sys.exit(f"{nom} : {erreur}")
    etape(nom, "fait")

# L'aperçu est un plus : son échec n'annule pas le PDF déjà rendu.
try:
    montrer_modeles()
except Exception as erreur:
    print(t("Aperçu des modèles impossible : ", "Template preview failed: ") + str(erreur))
