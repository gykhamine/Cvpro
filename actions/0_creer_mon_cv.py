# 0_creer_mon_cv.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import etape, t
from formulaire import envoyer_formulaire, recevoir

etape(t("Préparation du formulaire", "Preparing the form"))
envoyer_formulaire()
etape(t("Formulaire envoyé", "Form sent"), "fait")
input(t("Touchez « Générer mon CV » dans le formulaire, puis revenez valider ici : ",
        "Tap “Generate my CV” in the form, then come back and confirm here: "))
recevoir()
