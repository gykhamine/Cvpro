# 0_creer_mon_cv.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import etape, t
from clients import selectionner
from formulaire import envoyer_formulaire, recevoir

selectionner()
etape(t("Préparation du formulaire", "Preparing the form"))
envoyer_formulaire()
etape(t("Formulaire envoyé", "Form sent"), "fait")
recevoir()
