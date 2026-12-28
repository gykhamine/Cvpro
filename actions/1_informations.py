# 1_informations.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import charger, demander, enregistrer_et_dire, saisir_lignes, t
from cvpro.donnees import FIELDS

EN = {"name": "Full name", "title": "Title / target job", "email": "E-mail",
      "phone": "Phone", "address": "Address", "summary": "About me"}

d = charger()
for cle, libelle, long in FIELDS:
    saisie = saisir_lignes if long else demander
    d[cle] = saisie(t(libelle, EN[cle]), d[cle])
enregistrer_et_dire(d)
