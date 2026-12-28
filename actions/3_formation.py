# 3_formation.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import modifier_liste, t

modifier_liste("edu", [t(*x) for x in (('Diplôme', 'Degree'), ('Établissement', 'School'), ('Période', 'Period'), ('Description', 'Description'))], t('Formation', 'Education'))
