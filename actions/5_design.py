# 5_design.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

import re

from commun import charger, choisir, demander, enregistrer_et_dire, t
from cvpro.donnees import DESIGNS

d = charger()
d["design"] = choisir(t("Modèle", "Template"), [m["n"] for m in DESIGNS], d["design"])
for cle, fr, en in (("accent", "Couleur principale", "Main colour"),
                    ("side", "Couleur du fond coloré", "Background colour")):
    s = demander(t(fr, en) + " #RRGGBB", d[cle])
    if re.fullmatch("#[0-9a-fA-F]{6}", s):
        d[cle] = s
    else:
        print(t("Couleur ignorée : ", "Colour ignored: ") + s)
enregistrer_et_dire(d)
