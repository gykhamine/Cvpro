# 0_creer_mon_cv.py — COMPÉTENCE
"""Ouvre le formulaire : toute la saisie se fait sur la page."""
import sys
sys.path.insert(0, ".")

from commun import etape, t
from cvpro import serveur

etape("CV Pro", port=serveur.PORT)
try:
    serveur.main()
except OSError:
    print(t("Formulaire déjà ouvert : ", "Form already open: ") + f"http://{serveur.HOTE}:{serveur.PORT}/")
