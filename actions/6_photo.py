# 6_photo.py — COMPÉTENCE
import sys
sys.path.insert(0, ".")

from commun import charger, demander, enregistrer_et_dire, oui, t
from cvpro import photo

d = charger()
if d["photo"] and oui(t("Retirer la photo ?", "Remove the photo?")):
    d["photo"] = ""
else:
    chemin = input(t("Photo (file, vide : garder) : ", "Photo (file, empty: keep): ")).strip()
    if chemin:
        d["photo"] = photo.importer(chemin)
    for cle, fr, en, maxi, mini in (("zoom", "Zoom", "Zoom", 3, 1),
                                    ("px", "Cadrage horizontal", "Horizontal framing", 1, 0),
                                    ("py", "Cadrage vertical", "Vertical framing", 1, 0)):
        s = demander(f"{t(fr, en)} {mini} - {maxi}", str(d[cle]))
        try:
            d[cle] = min(maxi, max(mini, float(s.replace(",", "."))))
        except ValueError:
            print(t("Valeur ignorée : ", "Value ignored: ") + s)
enregistrer_et_dire(d)
