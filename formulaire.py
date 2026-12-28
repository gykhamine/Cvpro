"""Page formulaire : toucher un modèle valide et copie les réponses."""
import base64
import json

from commun import envoyer_page, t
from cvpro.donnees import AREAS, DESIGNS, FIELDS, LISTS, charger

EN = ["Full name", "Title / target job", "E-mail", "Phone", "Address", "About me"]
EN_LISTES = {"exp": ("Experience", ["Position", "Company", "Period", "Description"]),
             "edu": ("Education", ["Degree", "School", "Period", "Description"])}
EN_ZONES = ["Skills", "Languages", "Interests"]

JS = """
const $=(p,n,a={})=>{const e=Object.assign(document.createElement(n),a);p.append(e);return e};
const f=document.getElementById('f'), D=C.donnees, lire={};
function champ(p,libelle,valeur,long){const l=$(p,'label',{textContent:libelle});
  const e=$(l,long?'textarea':'input',{value:valeur||''});if(long)e.rows=4;return e}
for(const [cle,libelle,long] of C.champs){const e=champ(f,libelle,D[cle],long);lire[cle]=()=>e.value.trim()}
function groupe(titre,depart,creer){const s=$(f,'fieldset');$(s,'legend',{textContent:titre});
  const boite=$(s,'div'),liste=[];
  const ajouter=v=>{const d=$(boite,'div',{className:'bloc'}),item={lire:creer(d,v)};liste.push(item);
    $(d,'button',{type:'button',textContent:C.retirer,onclick:()=>{d.remove();liste.splice(liste.indexOf(item),1)}})};
  (depart.length?depart:[null]).forEach(ajouter);
  $(s,'button',{type:'button',textContent:C.ajouter,onclick:()=>ajouter(null)});
  return ()=>liste.map(i=>i.lire())}
for(const [cle,titre,noms] of C.listes){const g=groupe(titre,D[cle].filter(r=>r.some(x=>x)),(d,v)=>{
    const c=noms.map((n,i)=>champ(d,n,v&&v[i],i===3));return ()=>c.map(e=>e.value.trim())});
  lire[cle]=()=>g().filter(r=>r.some(x=>x))}
for(const [cle,titre] of C.zones){const g=groupe(titre,D[cle].split('\\n').filter(x=>x),(d,v)=>{
    const e=champ(d,titre,v);return ()=>e.value.trim()});lire[cle]=()=>g().filter(x=>x).join('\\n')}
for(const [cle,libelle] of C.couleurs){const e=champ(f,libelle,'');e.type='color';e.value=D[cle];lire[cle]=()=>e.value}
let photo='';const p=champ(f,C.photo,'');p.type='file';p.accept='image/*';
p.onchange=async()=>{const i=await createImageBitmap(p.files[0]),k=Math.min(1,600/Math.max(i.width,i.height));
  const c=Object.assign(document.createElement('canvas'),{width:i.width*k,height:i.height*k});
  const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);
  x.drawImage(i,0,0,c.width,c.height);photo=c.toDataURL('image/jpeg',.8).split(',')[1]};
let retirer;if(D.a_photo){const l=$(f,'label',{textContent:C.retirer_photo});retirer=$(l,'input',{type:'checkbox'})}
$(f,'h2',{textContent:C.choisir});const g=$(f,'div',{className:'grille'});
C.modeles.forEach((m,n)=>{const b=$(g,'button',{type:'button'});
  if(m.image)$(b,'img',{src:'data:image/png;base64,'+m.image,alt:m.nom});
  $(b,'span',{textContent:m.nom});b.onclick=()=>valider(n,b)});
const etat=$(f,'p'),sortie=$(f,'textarea',{readOnly:true,hidden:true,rows:4});
async function valider(n,b){
  if(!lire.name()){etat.textContent=C.nom_requis;etat.scrollIntoView();return}
  const r={design:n,photo:retirer&&retirer.checked?'-':photo};for(const k in lire)r[k]=lire[k]();
  g.querySelectorAll('button').forEach(x=>x.classList.toggle('choisi',x===b));
  sortie.value=JSON.stringify(r);sortie.hidden=false;sortie.select();
  let ok=false;try{await navigator.clipboard.writeText(sortie.value);ok=true}
  catch(e){try{ok=document.execCommand('copy')}catch(x){}}
  etat.textContent=ok?C.copie:C.copier;etat.scrollIntoView()}
"""

CSS = """body{font-family:sans-serif;margin:12px;max-width:640px}
label{display:block;margin:8px 0}input,textarea{display:block;width:100%;box-sizing:border-box;font:inherit;padding:8px}
input[type=checkbox]{width:auto}input[type=color]{height:44px}
.bloc{border-bottom:1px solid #bbb;padding-bottom:8px}button{font:inherit;padding:10px;margin:4px 0}
.grille{display:grid;grid-template-columns:1fr 1fr;gap:8px}.grille img{width:100%;display:block}
.choisi{outline:4px solid #1f6f8b}"""


def vignettes(d):
    """Première page de chaque modèle ; sans PyMuPDF, les noms seuls."""
    if not d["name"].strip():
        d = dict(d, name="Alex Martin", title=t("Exemple", "Sample"), skills="Python\nLinux")
    for i, m in enumerate(DESIGNS):
        image = ""
        try:
            from cvpro.rendu_pdf import pages_png
            image = base64.b64encode(pages_png(dict(d, design=i), 0.5)[0]).decode()
        except Exception as erreur:
            print(f"{m['n']} : {erreur}")
        yield {"nom": m["n"], "image": image}


def envoyer_formulaire():
    d = charger()
    modeles = list(vignettes(d))
    donnees = dict(d, a_photo=bool(d["photo"]), photo="")
    config = {
        "donnees": donnees, "modeles": modeles,
        "champs": [(c, t(fr, EN[i]), long) for i, (c, fr, long) in enumerate(FIELDS)],
        "listes": [(c, t(fr, EN_LISTES[c][0]), [t(n, EN_LISTES[c][1][i]) for i, n in enumerate(noms)])
                   for c, (fr, noms) in LISTS.items()],
        "zones": [(c, t(fr.split(" (")[0], EN_ZONES[i])) for i, (c, fr) in enumerate(AREAS)],
        "couleurs": [("accent", t("Couleur principale", "Main colour")),
                     ("side", t("Couleur du fond", "Background colour"))],
        "ajouter": t("Ajouter", "Add"), "retirer": t("Retirer", "Remove"), "photo": "Photo",
        "retirer_photo": t("Retirer la photo actuelle", "Remove the current photo"),
        "choisir": t("Touchez un modèle pour valider", "Tap a template to confirm"),
        "nom_requis": t("Le nom est obligatoire.", "The name is required."),
        "copie": t("Réponses copiées. Touchez « Retour à Serena », puis lancez « Valider le formulaire ».",
                   "Answers copied. Tap “Back to Serena”, then run “Submit the form”."),
        "copier": t("Copiez tout le texte ci-dessous, puis lancez « Valider le formulaire ».",
                    "Copy all the text below, then run “Submit the form”."),
    }
    brut = json.dumps(config, ensure_ascii=False).replace("<", "\\u003c")
    envoyer_page('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
                 f'<style>{CSS}</style><h1>CV</h1><form id="f" onsubmit="return false"></form>'
                 f'<script>const C={brut};{JS}</script>', "CV")


def appliquer(texte):
    """Vérifie les réponses du formulaire et rend les données du CV."""
    import io
    import re
    from cvpro import photo
    r = json.loads(texte)
    d = charger()
    for cle, *_ in FIELDS + AREAS:
        d[cle] = str(r[cle])
    for cle in LISTS:
        d[cle] = [[str(v) for v in x[:4]] for x in r[cle] if len(x) == 4] or [["", "", "", ""]]
    for cle in ("accent", "side"):
        if re.fullmatch("#[0-9a-fA-F]{6}", r[cle]):
            d[cle] = r[cle]
    d["design"] = min(len(DESIGNS) - 1, max(0, int(r["design"])))
    if r["photo"] == "-":
        d["photo"] = ""
    elif r["photo"]:
        d["photo"] = photo.importer(io.BytesIO(base64.b64decode(r["photo"])))
    return d
