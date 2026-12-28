"""Constantes, données du CV et sauvegarde (remplace localStorage)."""
import json
import os
from pathlib import Path

W, H = 595, 842

DESIGNS = [
    {"n": "Moderne", "side": "left", "fill": True, "round": True},
    {"n": "Élégant", "side": "right", "fill": True, "round": False, "serif": True},
    {"n": "Bandeau", "band": True, "round": False},
    {"n": "Classique", "bar": True, "round": False, "serif": True},
    {"n": "Épuré", "head": True, "round": True},
    {"n": "Chronologie", "side": "left", "timeline": True, "round": True},
]
FIELDS = [("name", "Nom complet", False), ("title", "Titre / poste visé", False),
          ("email", "E-mail", False), ("phone", "Téléphone", False),
          ("address", "Adresse", False), ("summary", "Profil", True)]
LISTS = {
    "exp": ("Expériences", ["Poste", "Entreprise", "Période", "Description"]),
    "edu": ("Formation", ["Diplôme", "Établissement", "Période", "Description"]),
}
AREAS = [("skills", "Compétences (une par ligne)"), ("langs", "Langues (une par ligne)"),
         ("hobbies", "Centres d'intérêt (une par ligne)")]


def vide():
    d = {"design": 0, "accent": "#1f6f8b", "side": "#1f3a5f",
         "police": "auto", "taille": 1.0, "forme": "auto",
         "zoom": 1.0, "px": 0.5, "py": 0.5, "photo": "",
         "exp": [["", "", "", ""]], "edu": [["", "", "", ""]]}
    for cle, *_ in FIELDS + AREAS:
        d[cle] = ""
    return d


def apparence(d, design):
    """Police et forme de photo : le choix de la personne, sinon celui du modèle."""
    famille = d["police"] if d["police"] != "auto" else "serif" if design.get("serif") else "sans"
    rond = design["round"] if d["forme"] == "auto" else d["forme"] == "rond"
    return famille, rond


def lignes(d, cle):
    return [s.strip() for s in (d.get(cle) or "").split("\n") if s.strip()]


def sans_marque(s):
    """Retire un tiret ou un point déjà tapé, pour ne pas doubler la puce."""
    return s.strip().lstrip("-–•* ").strip()


def rangees(d, cle):
    return [r for r in d[cle] if any(v.strip() for v in r)]


def contacts(d):
    return [v for v in (d["phone"], d["email"], d["address"]) if v and v.strip()]


def fichier_donnees():
    base = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(base) / "cvpro" / "donnees.json"


def charger():
    d = vide()
    try:
        lu = json.loads(fichier_donnees().read_text(encoding="utf-8"))
        d.update({k: v for k, v in lu.items() if k in d})
    except (OSError, ValueError, AttributeError):
        pass
    return d


def enregistrer(d):
    chemin = fichier_donnees()
    try:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        provisoire = chemin.with_suffix(".tmp")
        provisoire.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
        provisoire.replace(chemin)
    except OSError as erreur:
        print(f"CV Pro : sauvegarde impossible ({erreur})")
