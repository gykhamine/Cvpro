"""Un dossier par client : clients/<nom>/cv.txt garde ses réponses."""
import json
import re
from pathlib import Path

from commun import choisir, t
from cvpro.donnees import charger, enregistrer, vide

CLIENTS = Path("clients")


def garder(d):
    nom = re.sub(r"[^\w-]+", "_", d["name"]).strip("_") or "sans_nom"
    (CLIENTS / nom).mkdir(parents=True, exist_ok=True)
    (CLIENTS / nom / "cv.txt").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def selectionner():
    """Charge le client choisi (ou un CV vide) avant d'ouvrir le formulaire."""
    fiches = sorted(CLIENTS.glob("*/cv.txt"))
    if not fiches:
        d = charger()
        if d["name"].strip():
            garder(d)
            fiches = sorted(CLIENTS.glob("*/cv.txt"))
    if not fiches:
        return
    noms = [t("Nouveau client", "New client")] + [f.parent.name for f in fiches]
    n = choisir("Client", noms, 0)
    d = vide()
    if n:
        d.update(json.loads(fiches[n - 1].read_text(encoding="utf-8")))
    enregistrer(d)
