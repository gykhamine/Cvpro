"""Page formulaire : « Générer » crée le PDF dans la page."""
import json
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
        "telecharger": t("Télécharger le PDF", "Download the PDF"),
    }
    brut = json.dumps(config, ensure_ascii=False).replace("<", "\\u003c")
    css = (ICI / "formulaire.css").read_text(encoding="utf-8")
    js = (ICI / "formulaire.js").read_text(encoding="utf-8")
    envoyer_page('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                 f'<style>{css}</style><h1>{t("Votre CV", "Your CV")}</h1><label>{config["libelle_client"]}<select id="client"></select></label><form id="f" onsubmit="return false"></form>'
                 f'<script>const C={brut};function lancer(){{{js}}}{CHOIX_CLIENT}</script>', "CV")
