# 2_experiences.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import modifier_liste, t

modifier_liste("exp", [t(*x) for x in (('Poste', 'Position'), ('Entreprise', 'Company'), ('Période', 'Period'), ('Description', 'Description'))], t('Expérience', 'Experience'))
