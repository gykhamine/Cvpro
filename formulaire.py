"""Page formulaire : « Générer » envoie les réponses, la page reçoit le PDF."""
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
        "debut": t("Début", "Start"), "fin": t("Fin", "End"), "en_cours": t("En cours", "Ongoing"),
        "present": t("Présent", "Present"), "periode_actuelle": t("Période enregistrée : ", "Saved period: "),
        "ordre": t("La fin précède le début.", "The end is before the start."),
        "format_tel": t("6 à 20 caractères : chiffres, espaces, + ( ) . -", "6 to 20 characters: digits, spaces, + ( ) . -"),
        "format_email": t("Adresse incomplète, exemple : nom@domaine.fr", "Incomplete address, example: name@domain.com"),
        "sortie": t("Type de sortie", "Output type"),
        "formats": [("pdf", "PDF"), ("docx", "Word (.docx)"), ("png", t("Image (.png)", "Image (.png)"))],
        "cadrage": [("zoom", "Zoom", 1, 3), ("px", t("Cadrage horizontal", "Horizontal framing"), 0, 1),
                    ("py", t("Cadrage vertical", "Vertical framing"), 0, 1)],
        "cours": t("Création du fichier en cours.", "Creating the file."),
        "pret": t("Touchez le lien pour télécharger.", "Tap the link to download."),
        "echec": t("Le fichier n'a pas été créé.", "The file was not created."),
        "absent": t("Le fichier n'est pas disponible. Recommencez.", "The file is not available. Try again."),
    }
    brut = json.dumps(config, ensure_ascii=False).replace("<", "\\u003c")
    css = (ICI / "formulaire.css").read_text(encoding="utf-8")
    js = (ICI / "formulaire.js").read_text(encoding="utf-8")
    envoyer_page('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                 f'<style>{css}</style><h1>{t("Votre CV", "Your CV")}</h1><label>{config["libelle_client"]}<select id="client"></select></label><form id="f" onsubmit="return false"></form>'
                 f'<script>const C={brut};function lancer(){{{js}}}{CHOIX_CLIENT}</script>', "CV")


def appliquer(r):
    """Vérifie les réponses du formulaire et rend les données du CV."""
    import io
    import re
    from cvpro import photo
    from clients import lire
    d = lire(r["client"]) if "client" in r else charger()
    for cle, *_ in FIELDS + AREAS:
        d[cle] = str(r[cle])
    for cle, forme in (("email", r"[^@\s]+@[^@\s]+"), ("phone", r"[+0-9 ().-]{6,20}")):
        d[cle] = d[cle].strip()
        if d[cle] and not re.fullmatch(forme, d[cle]):
            sys.exit(t("Format refusé : ", "Invalid format: ") + d[cle])
    for cle in LISTS:
        d[cle] = [[str(v) for v in x[:4]] for x in r[cle] if len(x) == 4] or [["", "", "", ""]]
    for cle in ("accent", "side"):
        if re.fullmatch("#[0-9a-fA-F]{6}", r[cle]):
            d[cle] = r[cle]
    d["design"] = min(len(DESIGNS) - 1, max(0, int(r["design"])))
    for cle, permis in (("police", ("auto", "sans", "serif", "mono")), ("forme", ("auto", "rond", "carre"))):
        if r[cle] in permis:
            d[cle] = r[cle]
    for cle, mini, maxi in (("zoom", 1, 3), ("px", 0, 1), ("py", 0, 1)):
        d[cle] = min(maxi, max(mini, float(r[cle])))
    d["taille"] = min(1.1, max(0.9, float(r["taille"])))
    if r["photo"] == "-":
        d["photo"] = ""
    elif r["photo"]:
        d["photo"] = photo.importer(io.BytesIO(base64.b64decode(r["photo"])))
    return d


def recevoir(reponses):
    """Enregistre les réponses de la page et crée le PDF."""
    from commun import enregistrer, exporter
    from clients import garder
    from cvpro.rendu_pdf import vers_pdf, vers_png
    from cvpro.rendu_word import vers_docx

    d = appliquer(reponses)
    enregistrer(d)
    garder(d)
    sorties = {"pdf": vers_pdf, "docx": vers_docx, "png": vers_png}
    extension = reponses.get("format", "pdf")
    if extension not in sorties:
        sys.exit(t("Type de sortie inconnu : ", "Unknown output type: ") + str(extension))
    exporter(sorties[extension], extension)
