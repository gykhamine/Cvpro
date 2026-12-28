"""Fonctions de base Serena (section 2) et fonctions partagées par les boutons."""
import base64
import os
import re
import sys
from pathlib import Path

from cvpro.donnees import DESIGNS, charger, enregistrer


def envoyer_au_canal(source, nom=None):
    import os, shutil
    canal = os.environ.get('SERENA_CANAL') or os.path.abspath('canal_serena')
    os.makedirs(canal, exist_ok=True)
    source = os.path.abspath(source)
    nom = os.path.basename(nom or source).lstrip('.')
    temp = os.path.join(canal, '.' + nom + '.part')
    if os.path.isdir(source):
        temp = shutil.make_archive(temp, 'zip', source)
        nom = nom if nom.endswith('.zip') else nom + '.zip'
    else:
        shutil.copyfile(source, temp)
    cible = os.path.join(canal, nom)
    os.replace(temp, cible)
    return cible


def envoyer_page(source, titre='page'):
    import os
    if not str(source).lstrip().startswith('<'):
        with open(source, encoding='utf-8') as f:
            source = f.read()
    canal = os.environ.get('SERENA_CANAL') or os.path.abspath('canal_serena')
    os.makedirs(canal, exist_ok=True)
    nom = ''.join((c if c.isalnum() or c in ' -_' else '_' for c in titre)).strip() or 'page'
    cible = os.path.join(canal, nom + '.page.html')
    with open(cible + '.part', 'w', encoding='utf-8') as f:
        f.write(str(source))
    os.replace(cible + '.part', cible)
    return cible


def parler(texte, voix=''):
    import json, os, time
    canal = os.environ.get('SERENA_CANAL') or os.path.abspath('canal_serena')
    os.makedirs(canal, exist_ok=True)
    nom = str(time.time_ns()) + '.voix.txt'
    temp = os.path.join(canal, '.' + nom + '.part')
    with open(temp, 'w', encoding='utf-8') as f:
        json.dump({'texte': str(texte), 'voix': voix}, f)
    os.replace(temp, os.path.join(canal, nom))


def etape(nom, etat='cours', port=None):
    import json, os
    if (chemin := os.environ.get('SERENA_ETAPES')):
        with open(chemin, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'nom': nom, 'etat': etat, 'port': port}) + '\n')
    print(f'[{etat}] {nom}', flush=True)


def api(route, corps=None):
    import json, os, urllib.error, urllib.request
    requete = urllib.request.Request(os.environ['SERENA_API_URL'] + route, None if corps is None else json.dumps(corps).encode(), {'X-GY-Plugin-Token': os.environ['SERENA_API_TOKEN'], 'Content-Type': 'application/json'})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(requete) as reponse:
            resultat = json.load(reponse)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(json.load(exc).get('error', str(exc))) from None
    return resultat.get('data')


class ProjetOuvert:

    def __init__(self, racine):
        from pathlib import Path
        self.racine = Path(racine).resolve()
        self.nom = self.racine.name

    def chemin(self, relatif='.'):
        cible = (self.racine / relatif).resolve()
        if not cible.is_relative_to(self.racine):
            raise ValueError(f'Hors du projet : {relatif}')
        return cible

    def lire(self, relatif):
        return api('/files/read', {'path': str(self.chemin(relatif))})['content']

    def ecrire(self, relatif, texte):
        cible = self.chemin(relatif)
        if not cible.exists():
            api('/files/create', {'path': str(cible)})
        api('/files/write', {'path': str(cible), 'content': texte})


def projet_ouvert():
    chemin = (api('/project') or {}).get('path')
    if not chemin:
        raise RuntimeError('Aucun projet ouvert dans Serena')
    return ProjetOuvert(chemin)


def demander_appareil(appareil, titre='', **options):
    import json
    reponse = input('[appareil] ' + json.dumps({'appareil': appareil, 'titre': titre, 'options': options}))
    if not reponse:
        return None
    r = json.loads(reponse)
    if 'erreur' in r:
        raise RuntimeError(r['erreur'])
    if 'fichier_donnees' in r:
        with open(r['fichier_donnees'], encoding='utf-8') as f:
            return json.load(f)
    return r['chemin'] if 'chemin' in r else r['donnees']


def flux_appareil(appareil, titre='', **options):
    import os, uuid
    session = uuid.uuid4().hex
    while True:
        morceau = demander_appareil(appareil, titre, direct=True, session=session, **options)
        if morceau is None:
            return
        try:
            yield morceau
        finally:
            if isinstance(morceau, str):
                dossier = os.path.dirname(morceau)
                if os.path.basename(os.path.dirname(dossier)) == 'entrees':
                    os.remove(morceau)
                    os.rmdir(dossier)


# ---------- CV Pro ----------
try:
    import serena
    LANGUE = str(serena.app.config.get("language") or "fr")
except Exception:
    LANGUE = "fr"

SORTIES = Path("sorties")


def t(fr, en):
    return en if LANGUE.startswith("en") else fr


def demander(libelle, actuel=""):
    """Vide : garde la valeur. '-' : efface. La valeur actuelle va dans le Log :
    dans la question, un mot comme « file » ouvrirait le sélecteur de fichiers."""
    if actuel:
        print(t(f"{libelle}, actuel : {actuel}", f"{libelle}, current: {actuel}"))
    s = input(libelle + " : ").strip()
    return "" if s == "-" else s or actuel


def saisir_lignes(libelle, actuel=""):
    """Saisie de plusieurs lignes : une question par ligne, vide pour terminer."""
    lignes = [x for x in actuel.split("\n") if x.strip()]
    if lignes:
        print(t(f"{libelle}, contenu actuel :", f"{libelle}, current content:"))
        print("\n".join("- " + x for x in lignes))
        if not oui(t(f"Modifier : {libelle} ?", f"Edit: {libelle}?")):
            return actuel
        if not oui(t("Garder ces lignes et en ajouter ?", "Keep these lines and add more?")):
            lignes = []
    while s := input(f"{libelle} {len(lignes) + 1} " + t("(vide : terminer) : ", "(empty: done): ")).strip():
        lignes.append(s)
        print("+ " + s)
    return "\n".join(lignes)


def oui(question):
    return input(question + " (y/n) ").strip().lower().startswith(("y", "o"))


def choisir(titre, noms, actuel):
    for n, nom in enumerate(noms, 1):
        print(f"{n}. {nom}")
    s = input(f"{titre} " + t(f"(numéro, actuel : {actuel + 1}) : ", f"(number, current: {actuel + 1}): ")).strip()
    return int(s) - 1 if s.isdigit() and 0 < int(s) <= len(noms) else actuel


def enregistrer_et_dire(d):
    enregistrer(d)
    print(t("Enregistré.", "Saved."))


def modifier_liste(cle, noms, titre):
    while oui(t(f"Ajouter ou modifier : {titre} ?", f"Add or edit: {titre}?")):
        d = charger()
        liste = [r for r in d[cle] if any(r)]
        for n, r in enumerate(liste, 1):
            print(f"{n}. {r[0]} - {r[1]} ({r[2]})")
        s = input(t("Numéro à modifier (vide : ajouter) : ", "Number to edit (empty: add): ")).strip() if liste else ""
        i = int(s) - 1 if s.isdigit() and 0 < int(s) <= len(liste) else None
        if i is not None and oui(t("Supprimer cette entrée ?", "Delete this entry?")):
            del liste[i]
        else:
            ancien = liste[i] if i is not None else [""] * 4
            entree = [demander(nom, v) for nom, v in zip(noms[:3], ancien)]
            entree.append(saisir_lignes(noms[3], ancien[3]))
            if i is not None:
                liste[i] = entree
            elif any(entree):
                liste.append(entree)
        d[cle] = liste or [["", "", "", ""]]
        enregistrer_et_dire(d)


def exporter(produire, extension):
    d = charger()
    if not d["name"].strip():
        sys.exit(t("Nom manquant : remplissez d'abord les informations.", "Name missing: fill in your details first."))
    nom = re.sub(r"[^\w-]+", "_", d["name"]).strip("_") or "sans_nom"
    SORTIES.mkdir(exist_ok=True)
    chemin = SORTIES / f"CV_{nom}.{extension}"
    chemin.write_bytes(produire(d))
    if not chemin.stat().st_size:
        sys.exit(t("Fichier vide.", "Empty file."))
    lien = base64.b64encode(chemin.read_bytes()).decode()
    page = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<style>body{font-family:sans-serif;margin:16px}a{display:block;padding:14px;border:1px solid;text-align:center}</style>'
            f'<a download="{chemin.name}" href="data:application/octet-stream;base64,{lien}">'
            f'{t("Télécharger", "Download")} {chemin.name}</a>')
    if len(page.encode()) > 5_000_000:
        sys.exit(t("Fichier trop lourd pour une page (5 Mo).", "File too large for a page (5 MB)."))
    envoyer_page(page, "CV")


def montrer_modeles():
    """Page avec la première page du CV dans chaque modèle, en image."""
    from cvpro.rendu_pdf import pages_png
    d = charger()
    if not d["name"].strip():
        d.update(name="Alex Martin", title=t("Exemple", "Sample"), email="alex@example.com",
                 summary=t("Aperçu du modèle.", "Template preview."), skills="Python\nLinux",
                 exp=[["Poste", "Entreprise", "2024", "Mission"]])
    figures = []
    for i, m in enumerate(DESIGNS):
        image = base64.b64encode(pages_png(dict(d, design=i), 0.8)[0]).decode()
        choisi = t(" (choisi)", " (selected)") if i == d["design"] else ""
        figures.append(f'<figure><img src="data:image/png;base64,{image}" alt="{m["n"]}">'
                       f'<figcaption>{i + 1}. {m["n"]}{choisi}</figcaption></figure>')
        print(f"{i + 1}. {m['n']}{choisi}")
    envoyer_page('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                 '<style>body{font-family:sans-serif;margin:12px;display:grid;gap:16px;'
                 'grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}figure{margin:0}'
                 'img{width:100%;border:1px solid #888}</style>' + "".join(figures),
                 t("Modèles", "Templates"))
