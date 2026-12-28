# 1_informations.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import charger, demander, enregistrer_et_dire, t
from cvpro.donnees import FIELDS

EN = {"name": "Full name", "title": "Title / target job", "email": "E-mail",
      "phone": "Phone", "address": "Address", "summary": "Profile"}

d = charger()
for cle, libelle, long in FIELDS:
    d[cle] = demander(t(libelle, EN[cle]), d[cle], long)
enregistrer_et_dire(d)
