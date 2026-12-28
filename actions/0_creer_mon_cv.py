# 0_creer_mon_cv.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import donnees
from formulaire import envoyer_formulaire, recevoir

reponses = donnees()
if reponses is None:
    envoyer_formulaire()
else:
    recevoir(reponses)
