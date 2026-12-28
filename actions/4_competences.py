# 4_competences.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import charger, demander, enregistrer_et_dire, t

d = charger()
for cle, fr, en in (("skills", "Compétences", "Skills"), ("langs", "Langues", "Languages"),
                    ("hobbies", "Centres d'intérêt", "Interests")):
    d[cle] = demander(t(fr, en), d[cle], True)
enregistrer_et_dire(d)
