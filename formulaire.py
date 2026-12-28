"""Page formulaire : « Générer » copie les réponses, le Log crée le CV."""
import base64
import json
import sys
from pathlib import Path

from commun import envoyer_page, t
from cvpro.donnees import AREAS, DESIGNS, FIELDS, LISTS, charger, vide

EN = ["Full name", "Title / target job", "E-mail", "Phone", "Address", "About me"]
EN_LISTES = {"exp": ("Experience", ["Position", "Company", "Period", "Description"]),
             "edu": ("Education", ["Degree", "School", "Period", "Description"])}
EN_ZONES = ["Skills", "Languages", "Interests"]

ICI = Path(__file__).parent

# Changer de client reconstruit le formulaire avec son CV, sans quitter la page.
CHOIX_CLIENT = """const s=document.getElementById('client');
for(const [v,n] of [['',C.nouveau],...Object.keys(C.clients).map(k=>[k,k])])s.add(new Option(n,v));
s.value=C.client;s.onchange=()=>{C.client=s.value;C.donnees=C.clients[s.value]||C.vierge;
const f=document.getElementById('f');f.replaceWith(f.cloneNode(false));lancer()};lancer();"""


def envoyer_formulaire():
    d = charger()
    from clients import dossier, tous

    def pour_page(d):
        return dict(d, photo_actuelle=d["photo"], photo="", taille=f'{d["taille"]:.1f}')

    fiches = tous()
    actuel = dossier(d["name"]) if d["name"] else ""
    donnees = pour_page(d)
    config = {
        "donnees": donnees, "modeles": DESIGNS,
        "client": actuel if actuel in fiches else "", "vierge": pour_page(vide()),
        "clients": {nom: pour_page(x) for nom, x in fiches.items()},
        "libelle_client": "Client", "nouveau": t("Nouveau client", "New client"),
        "vous": t("Vos informations", "Your details"), "apparence": t("Apparence", "Appearance"),
        "profil": t("Profil", "Profile"), "generer": t("Générer mon CV", "Generate my CV"),
        "options": [
            ("police", t("Police", "Font"), [("auto", t("Celle du modèle", "Template default")), ("sans", "Helvetica"),
                                             ("serif", "Times"), ("mono", "Courier")]),
            ("taille", t("Taille du texte", "Text size"), [("0.9", t("Petite", "Small")), ("1.0", t("Normale", "Normal")),
                                                          ("1.1", t("Grande", "Large"))]),
            ("forme", t("Forme de la photo", "Photo shape"), [("auto", t("Celle du modèle", "Template default")),
                                                             ("rond", t("Ronde", "Round")), ("carre", t("Carrée", "Square"))])],
        "champs": [(c, t(fr, EN[i]), long) for i, (c, fr, long) in enumerate(FIELDS)],
        "listes": [(c, t(fr, EN_LISTES[c][0]), [t(n, EN_LISTES[c][1][i]) for i, n in enumerate(noms)])
                   for c, (fr, noms) in LISTS.items()],
        "zones": [(c, t(fr.split(" (")[0], EN_ZONES[i])) for i, (c, fr) in enumerate(AREAS)],
        "couleurs": [("accent", t("Couleur principale", "Main colour")),
                     ("side", t("Couleur du fond", "Background colour"))],
        "ajouter": t("Ajouter", "Add"), "retirer": t("Retirer", "Remove"), "photo": "Photo",
        "retirer_photo": t("Retirer la photo actuelle", "Remove the current photo"),
        "choisir": t("Choisissez un modèle", "Choose a template"),
        "nom_requis": t("Le nom est obligatoire.", "The name is required."),
        "copie": t("Réponses copiées. Touchez « Retour à Serena », puis collez dans le Log : le PDF arrivera dans l'onglet Canal.",
                   "Answers copied. Tap “Back to Serena”, then paste in the Log: the PDF will appear in the Canal tab."),
        "copier": t("Copiez tout le texte ci-dessous, revenez au Log et validez.",
                    "Copy all the text below, go back to the Log and confirm."),
    }
    brut = json.dumps(config, ensure_ascii=False).replace("<", "\\u003c")
    css = (ICI / "formulaire.css").read_text(encoding="utf-8")
    js = (ICI / "formulaire.js").read_text(encoding="utf-8")
    envoyer_page('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                 f'<style>{css}</style><h1>{t("Votre CV", "Your CV")}</h1><label>{config["libelle_client"]}<select id="client"></select></label><form id="f" onsubmit="return false"></form>'
                 f'<script>const C={brut};function lancer(){{{js}}}{CHOIX_CLIENT}</script>', "CV")


def appliquer(texte):
    """Vérifie les réponses du formulaire et rend les données du CV."""
    import io
    import re
    from cvpro import photo
    from clients import lire
    r = json.loads(texte)
    d = lire(r["client"]) if "client" in r else charger()
    for cle, *_ in FIELDS + AREAS:
        d[cle] = str(r[cle])
    for cle in LISTS:
        d[cle] = [[str(v) for v in x[:4]] for x in r[cle] if len(x) == 4] or [["", "", "", ""]]
    for cle in ("accent", "side"):
        if re.fullmatch("#[0-9a-fA-F]{6}", r[cle]):
            d[cle] = r[cle]
    d["design"] = min(len(DESIGNS) - 1, max(0, int(r["design"])))
    for cle, permis in (("police", ("auto", "sans", "serif", "mono")), ("forme", ("auto", "rond", "carre"))):
        if r[cle] in permis:
            d[cle] = r[cle]
    d["taille"] = min(1.1, max(0.9, float(r["taille"])))
    if r["photo"] == "-":
        d["photo"] = ""
    elif r["photo"]:
        d["photo"] = photo.importer(io.BytesIO(base64.b64decode(r["photo"])))
    return d


def recevoir():
    """Lit les réponses copiées, puis crée le PDF depuis le Log."""
    from commun import demander_appareil, enregistrer, etape, exporter
    from cvpro.rendu_pdf import vers_pdf

    lecture = t("Lecture des réponses", "Reading the answers")
    etape(lecture)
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
        etape(lecture, "echec")
        sys.exit(t("Réponses illisibles : ", "Unreadable answers: ") + str(erreur))
    enregistrer(d)
    from clients import garder
    garder(d)
    etape(lecture, "fait")
    etape("PDF")
    exporter(vers_pdf, "pdf")
    etape("PDF", "fait")
