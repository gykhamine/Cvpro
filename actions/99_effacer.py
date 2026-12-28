# 99_effacer.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import enregistrer, oui, t
from cvpro.donnees import vide

if oui(t("Effacer toutes les informations ?", "Erase all information?")):
    enregistrer(vide())
    print(t("CV effacé.", "CV erased."))
