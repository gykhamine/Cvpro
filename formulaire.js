const $=(p,n,a={})=>{const e=Object.assign(document.createElement(n),a);p.append(e);return e};
const f=document.getElementById('f'),D=C.donnees,lire={};
function champ(p,libelle,valeur,long){const l=$(p,'label',{textContent:libelle});
  const e=$(l,long?'textarea':'input',{value:valeur??''});if(long)e.rows=4;return e}
// Le refus s'affiche sous le champ quand on le quitte, puis disparaît dès que la valeur convient.
function signaler(e,message){const s=$(e.parentNode,'small',{textContent:message,hidden:true});
  const voirErreur=()=>{s.hidden=e.validity.valid;e.setAttribute('aria-invalid',!e.validity.valid)};
  e.addEventListener('blur',voirErreur);e.addEventListener('input',()=>{if(!s.hidden)voirErreur()})}
const bloc=titre=>{const s=$(f,'fieldset');$(s,'legend',{textContent:titre});return s};
const moi=bloc(C.vous);
for(const [cle,libelle,long] of C.champs){const e=champ(moi,libelle,D[cle],long);lire[cle]=()=>e.value.trim();
  if(cle==='name')e.required=true;
  if(cle==='email'){e.type='email';e.pattern='[^@\\s]+@[^@\\s]+';signaler(e,C.format_email)}
  if(cle==='phone'){Object.assign(e,{type:'tel',pattern:'[\\+0-9 \\(\\)\\.\\-]{6,20}',title:C.format_tel,oninput:()=>{const v=e.value.replace(/[^+0-9 ().\-]/g,'');if(v!==e.value)e.value=v}});signaler(e,C.format_tel)}}
// Une période est saisie en deux mois ; un ancien texte libre reste tant qu'aucune date n'est choisie.
function periode(p,valeur){
  const m=/^(\d\d)\/(\d{4})(?: - (?:(\d\d)\/(\d{4})|(Présent|Present)))?$/.exec(valeur||'');
  if(valeur&&!m)$(p,'p',{textContent:C.periode_actuelle+valeur});
  const mois=(libelle,v)=>{const e=champ(p,libelle,'');Object.assign(e,{type:'month',pattern:'\\d{4}-(0[1-9]|1[0-2])',placeholder:'2024-09'});e.value=v;return e};
  const debut=mois(C.debut,m?m[2]+'-'+m[1]:''),fin=mois(C.fin,m&&m[3]?m[4]+'-'+m[3]:'');
  const l=$(p,'label',{textContent:C.en_cours}),cours=$(l,'input',{type:'checkbox',checked:!!(m&&m[5])});
  const verifier=()=>{fin.disabled=cours.checked;debut.required=cours.checked||!!fin.value;
    fin.setCustomValidity(!cours.checked&&fin.value&&fin.value<debut.value?C.ordre:'')};
  p.addEventListener('input',verifier);verifier();
  const ecrire=v=>v.slice(5)+'/'+v.slice(0,4);
  return ()=>!debut.value?valeur||'':ecrire(debut.value)+(cours.checked?' - '+C.present:fin.value?' - '+ecrire(fin.value):'')}
function groupe(titre,depart,creer){const s=bloc(titre),boite=$(s,'div'),liste=[];
  const ajouter=v=>{const d=$(boite,'div',{className:'bloc'}),item={lire:creer(d,v)};liste.push(item);
    $(d,'button',{type:'button',textContent:C.retirer,onclick:()=>{d.remove();liste.splice(liste.indexOf(item),1)}})};
  (depart.length?depart:[null]).forEach(ajouter);
  $(s,'button',{type:'button',textContent:C.ajouter,onclick:()=>ajouter(null)});
  return ()=>liste.map(i=>i.lire())}
for(const [cle,titre,noms] of C.listes){const g=groupe(titre,D[cle].filter(r=>r.some(x=>x)),(d,v)=>{
    const c=noms.map((n,i)=>{if(i===2)return periode(d,v&&v[i]);const e=champ(d,n,v&&v[i],i===3);return ()=>e.value.trim()});return ()=>c.map(x=>x())});
  lire[cle]=()=>g().filter(r=>r.some(x=>x))}
for(const [cle,titre] of C.zones){const g=groupe(titre,D[cle].split('\n').filter(x=>x),(d,v)=>{
    const e=champ(d,titre,v);return ()=>e.value.trim()});lire[cle]=()=>g().filter(x=>x).join('\n')}
const style=bloc(C.apparence);
for(const [cle,libelle] of C.couleurs){const e=champ(style,libelle,'');e.type='color';e.value=D[cle];e.onchange=dessiner;lire[cle]=()=>e.value}
for(const [cle,libelle,choix] of C.options){const l=$(style,'label',{textContent:libelle}),e=$(l,'select');
  choix.forEach(([v,n])=>$(e,'option',{value:v,textContent:n}));e.value=String(D[cle]);e.onchange=dessiner;lire[cle]=()=>e.value}
for(const [cle,libelle,mini,maxi] of C.cadrage){const e=champ(style,libelle,'');
  Object.assign(e,{type:'range',min:mini,max:maxi,step:.05});e.value=D[cle];lire[cle]=()=>e.value}
let photo='',image=null;
function voir(b64){if(!b64){image=null;return dessiner()}const i=new Image();i.onload=()=>{image=i;dessiner()};i.src='data:image/jpeg;base64,'+b64}
const p=champ(style,'Photo','');p.type='file';p.accept='image/*';
p.onchange=async()=>{const i=await createImageBitmap(p.files[0]),k=Math.min(1,600/Math.max(i.width,i.height));
  const c=Object.assign(document.createElement('canvas'),{width:i.width*k,height:i.height*k}),x=c.getContext('2d');
  x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(i,0,0,c.width,c.height);
  photo=c.toDataURL('image/jpeg',.8).split(',')[1];voir(photo)};
let retirer;if(D.photo_actuelle){const l=$(style,'label',{textContent:C.retirer_photo});retirer=$(l,'input',{type:'checkbox'});
  retirer.onchange=()=>voir(retirer.checked?'':photo||D.photo_actuelle)}
const reponses=()=>{const r={photo:retirer&&retirer.checked?'-':photo};for(const k in lire)r[k]=lire[k]();return r};
const choix=bloc(C.choisir),g=$(choix,'div',{className:'grille'});
const toiles=C.modeles.map((m,n)=>{const b=$(g,'button',{type:'button',className:n===D.design?'choisi':'',onclick:()=>selectionner(n)});
  const c=$(b,'canvas',{width:595,height:842});$(b,'span',{textContent:m.n});return c});
let modele=D.design;
function selectionner(n){modele=n;g.querySelectorAll('button').forEach((b,i)=>b.classList.toggle('choisi',i===n));
  etat.textContent=''}
const sortieLabel=$(f,'label',{textContent:C.sortie}),format=$(sortieLabel,'select');
C.formats.forEach(([v,n])=>$(format,'option',{value:v,textContent:n}));
const bouton=$(f,'button',{id:'generer',type:'button',textContent:C.generer,onclick:generer});
const etat=$(f,'p',{role:'status'}),liens=$(f,'div'),journal=$(f,'pre');
f.addEventListener('input',e=>{if(e.target!==p){etat.textContent='';dessiner()}});
f.addEventListener('click',e=>{if(e.target.matches('fieldset button:not(.grille button)'))dessiner()});

function apercu(x,m,r){
  const fam={sans:'Helvetica,Arial,sans-serif',serif:'Times New Roman,serif',mono:'Courier New,monospace'}[r.police]||(m.serif?'Times New Roman,serif':'Helvetica,Arial,sans-serif');
  const k=+r.taille,A=r.accent,S=r.side,noir='#1c232b';
  const clair=h=>[1,3,5].reduce((t,i,j)=>t+parseInt(h.slice(i,i+2),16)*[.299,.587,.114][j],0)<140?'#fff':noir;
  const rect=(a,b,w,h,c)=>{x.fillStyle=c;x.fillRect(a,b,w,h)};
  function txt(col,s,t,gras,c){t*=k;x.font=(gras?'bold ':'')+t+'px '+fam;x.fillStyle=c||col.c;x.textAlign='left';
    for(const para of String(s||'').split('\n')){let ligne='';
      for(const mot of para.split(' ').concat(null)){const essai=ligne?ligne+' '+mot:mot;
        if(mot!==null&&(!ligne||x.measureText(essai).width<=col.w)){ligne=essai;continue}
        if(ligne){x.fillText(ligne,col.x,col.y+t,col.w);col.y+=t*1.35}ligne=mot}}}
  const col=(a,w,y,c)=>({x:a,w,y,c});
  const net=s=>s.trim().replace(/^[-–•* ]+/,'');
  const puce=(o,s,signe,t,gras)=>{if(!s.trim())return;const y=o.y,x0=o.x,w=o.w;o.x+=11;o.w-=11;txt(o,s,t,gras);
    x.fillStyle=o.c;x.fillText(signe,x0+1,y+t*r.taille);o.x=x0;o.w=w};
  const teinte=(h,q)=>'#'+[1,3,5].map(i=>{const v=parseInt(h.slice(i,i+2),16);return Math.round(v+(255-v)*q).toString(16).padStart(2,'0')}).join('');
  const titre=(o,s,c)=>{o.y+=8;
    if(m.bar){rect(o.x,o.y,o.w,20,teinte(A,.85));txt(col(o.x+8,o.w-16,o.y+2,noir),s.toUpperCase(),11.5,true);o.y+=28}
    else if(m.head){rect(o.x,o.y+1,4,14,A);const t=col(o.x+11,o.w-11,o.y,noir);txt(t,s,13,true);o.y=t.y+7}
    else{txt(o,s.toUpperCase(),11.5,true,c);rect(o.x,o.y+1,o.w,1,c);o.y+=9}};
  const portrait=(a,y,t)=>{if(!image)return 0;const rond=r.forme==='auto'?m.round:r.forme==='rond',c=Math.min(image.width,image.height)/r.zoom;
    x.save();if(rond){x.beginPath();x.arc(a+t/2,y+t/2,t/2,0,7);x.clip()}
    x.drawImage(image,(image.width-c)*r.px,(image.height-c)*r.py,c,c,a,y,t,t);x.restore();return t+14};
  const contacts=[r.phone,r.email,r.address].filter(v=>v);
  const identite=(o,c)=>{txt(o,r.name||'Alex Martin',24,true,c);txt(o,r.title,13,false,c);o.y+=6};
  const corps=o=>{if(r.summary){titre(o,C.profil,A);txt(o,r.summary,10)}
    for(const [cle,nom] of C.listes){if(!r[cle].length)continue;titre(o,nom,A);
      for(const [a,b,c,d] of r[cle]){const x0=o.x,w=o.w,q=m.timeline?14:11;
        if(m.timeline){rect(x0,o.y+3,6,6,A);o.x=x0+q;o.w=w-q;txt(o,a,11,true)}else{puce(o,a,'•',11,true);o.x=x0+q;o.w=w-q}
        txt(o,[b,c].filter(v=>v).join('  |  '),9.5,false,A);for(const l of d.split('\n'))puce(o,net(l),'–',10);
        o.x=x0;o.w=w;o.y+=8}}};
  const extras=(o,c)=>{for(const [cle,nom] of C.zones)if(r[cle]){titre(o,nom,c);for(const l of r[cle].split('\n'))puce(o,net(l),'•',10)}};
  rect(0,0,595,842,'#fff');
  if(m.side){const g0=m.side==='left',e=m.fill?clair(S):noir,t=m.fill?e:A;
    if(m.fill)rect(g0?0:405,0,190,842,S);if(m.timeline)rect(0,0,10,842,A);
    const s=col(g0?24:427,144,36,e),p=col(g0?214:32,349,40,noir);s.y+=portrait(s.x+12,s.y,120);
    if(contacts.length){titre(s,'Contact',t);contacts.forEach(v=>txt(s,v,9.5))}extras(s,t);identite(p,A);corps(p)}
  else{const L=image?415:515;
    if(m.band||m.head){const F=m.band?S:teinte(A,.9),e=clair(F),h=col(m.head&&image?150:40,L,34,e);
      const mesure=()=>{identite(h,e);txt(h,contacts.join('  |  '),9.5)};mesure();
      const bas=Math.max(h.y+18,image?(m.band?160:146):0);rect(0,0,595,bas,F);h.y=34;mesure();
      portrait(m.band?450:40,28,m.band?105:92);const o=col(40,515,bas+10,noir);corps(o);extras(o,A)}
    else{rect(0,0,595,12,A);const h=col(40,L,40,noir);identite(h,noir);txt(h,contacts.join('  |  '),9.5);
      portrait(465,34,90);const y=Math.max(h.y,image?128:0)+8;rect(40,y,515,2,A);const o=col(40,515,y+8,noir);corps(o);extras(o,A)}}}
function dessiner(){const r=reponses();toiles.forEach((c,i)=>apercu(c.getContext('2d'),C.modeles[i],r))}
const SCRIPT='actions/0_creer_mon_cv.py',serena=m=>parent.postMessage(m,'*');
function generer(){
  if(!lire.name()){etat.textContent=C.nom_requis;etat.scrollIntoView({block:'center'});return}
  if(!f.reportValidity())return;
  liens.replaceChildren();journal.textContent='';etat.textContent=C.cours;bouton.disabled=true;
  serena({serena:'lancer',script:SCRIPT,donnees:{format:format.value,client:C.client,design:modele,...reponses()}})}
onmessage=e=>{if(e.source!==parent)return;const m=e.data;
  if(m.serena==='etat'&&m.script===SCRIPT&&m.etat!=='cours'){bouton.disabled=false;
    if(m.etat==='reussi')m.fichiers.filter(n=>n.endsWith('.'+format.value)).forEach(nom=>serena({serena:'fichier',nom}));
    else{etat.textContent=C.echec;journal.textContent=[].concat(m.journal||[]).join('\n')}}
  if(m.serena==='fichier'){
    if(!m.blob){etat.textContent=C.absent;return}
    liens.replaceChildren();$(liens,'a',{href:URL.createObjectURL(m.blob),download:m.nom,textContent:m.nom});
    etat.textContent=C.pret;etat.scrollIntoView({block:'center'})}};
toiles&&(D.photo_actuelle?voir(D.photo_actuelle):dessiner());
