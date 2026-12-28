# 4_competences.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import charger, enregistrer_et_dire, saisir_lignes, t

d = charger()
for cle, fr, en in (("skills", "Compétence", "Skill"), ("langs", "Langue", "Language"),
                    ("hobbies", "Centre d'intérêt", "Interest")):
    d[cle] = saisir_lignes(t(fr, en), d[cle])
    enregistrer_et_dire(d)
