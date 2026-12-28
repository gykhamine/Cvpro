"""Un dossier par client : clients/<nom>/cv.txt garde ses réponses."""
import json
import re
from pathlib import Path

from cvpro.donnees import vide

CLIENTS = Path("clients")


def dossier(nom):
    return re.sub(r"[^\w-]+", "_", nom).strip("_") or "sans_nom"


def garder(d):
    nom = dossier(d["name"])
    (CLIENTS / nom).mkdir(parents=True, exist_ok=True)
    (CLIENTS / nom / "cv.txt").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def lire(nom):
    """Le CV d'un client, ou un CV vide."""
    d = vide()
    fiche = CLIENTS / dossier(nom) / "cv.txt"
    if nom and fiche.is_file():
        d.update(json.loads(fiche.read_text(encoding="utf-8")))
    return d


def tous():
    return {f.parent.name: lire(f.parent.name) for f in sorted(CLIENTS.glob("*/cv.txt"))}
