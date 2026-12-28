# 0_valider_formulaire.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import demander_appareil, enregistrer, etape, exporter, t
from cvpro.rendu_pdf import vers_pdf
from formulaire import appliquer

etape(t("Lecture des réponses", "Reading the answers"))
texte = ""
try:
    r = demander_appareil("presse_papiers", t("Réponses du formulaire", "Form answers"))
    texte = (r or {}).get("texte", "")
except RuntimeError as erreur:
    print(erreur)
if not texte.lstrip().startswith("{"):
    texte = input(t("Collez les réponses : ", "Paste the answers: "))
try:
    d = appliquer(texte)
except Exception as erreur:
    etape(t("Lecture des réponses", "Reading the answers"), "echec")
    sys.exit(t("Réponses illisibles : ", "Unreadable answers: ") + str(erreur))
enregistrer(d)
etape(t("Lecture des réponses", "Reading the answers"), "fait")
etape("PDF")
exporter(vers_pdf, "pdf")
etape("PDF", "fait")
