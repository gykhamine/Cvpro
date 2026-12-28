# 97_code_serena.py — COMPÉTENCE
"""Envoie dans Canal le code de Serena qui affiche les pages et les formulaires."""
import sys
sys.path.insert(0, ".")

from pathlib import Path

import serena

from commun import envoyer_au_canal, t

inspect = serena.module("inspect")
for nom in ("canal", "serveur_fichiers"):
    fichier = Path("sorties") / f"serena_{nom}.txt"
    fichier.parent.mkdir(exist_ok=True)
    try:
        fichier.write_text(inspect.getsource(getattr(serena, nom)), encoding="utf-8")
    except RuntimeError as erreur:
        sys.exit(f"{nom} : {erreur}")
    envoyer_au_canal(fichier)
    print(t("Disponible dans Canal : ", "Available in Canal: ") + fichier.name)
