const $=(p,n,a={})=>{const e=Object.assign(document.createElement(n),a);p.append(e);return e};
const f=document.getElementById('f'),D=C.donnees,lire={};
function champ(p,libelle,valeur,long){const l=$(p,'label',{textContent:libelle});
  const e=$(l,long?'textarea':'input',{value:valeur??''});if(long)e.rows=4;return e}
const bloc=titre=>{const s=$(f,'fieldset');$(s,'legend',{textContent:titre});return s};
const moi=bloc(C.vous);
for(const [cle,libelle,long] of C.champs){const e=champ(moi,libelle,D[cle],long);lire[cle]=()=>e.value.trim()}
function groupe(titre,depart,creer){const s=bloc(titre),boite=$(s,'div'),liste=[];
  const ajouter=v=>{const d=$(boite,'div',{className:'bloc'}),item={lire:creer(d,v)};liste.push(item);
    $(d,'button',{type:'button',textContent:C.retirer,onclick:()=>{d.remove();liste.splice(liste.indexOf(item),1)}})};
  (depart.length?depart:[null]).forEach(ajouter);
  $(s,'button',{type:'button',textContent:C.ajouter,onclick:()=>ajouter(null)});
  return ()=>liste.map(i=>i.lire())}
for(const [cle,titre,noms] of C.listes){const g=groupe(titre,D[cle].filter(r=>r.some(x=>x)),(d,v)=>{
    const c=noms.map((n,i)=>champ(d,n,v&&v[i],i===3));return ()=>c.map(e=>e.value.trim())});
  lire[cle]=()=>g().filter(r=>r.some(x=>x))}
for(const [cle,titre] of C.zones){const g=groupe(titre,D[cle].split('\n').filter(x=>x),(d,v)=>{
    const e=champ(d,titre,v);return ()=>e.value.trim()});lire[cle]=()=>g().filter(x=>x).join('\n')}
const style=bloc(C.apparence);
for(const [cle,libelle] of C.couleurs){const e=champ(style,libelle,'');e.type='color';e.value=D[cle];e.onchange=dessiner;lire[cle]=()=>e.value}
for(const [cle,libelle,choix] of C.options){const l=$(style,'label',{textContent:libelle}),e=$(l,'select');
  choix.forEach(([v,n])=>$(e,'option',{value:v,textContent:n}));e.value=String(D[cle]);e.onchange=dessiner;lire[cle]=()=>e.value}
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
const toiles=C.modeles.map((m,n)=>{const b=$(g,'button',{type:'button',onclick:()=>valider(n,b)});
  const c=$(b,'canvas',{width:595,height:842});$(b,'span',{textContent:m.n});return c});
const etat=$(f,'p',{role:'status'}),sortie=$(f,'textarea',{readOnly:true,hidden:true,rows:4});
$(f,'button',{id:'calcul',type:'button',textContent:C.recalculer,onclick:()=>{dessiner();g.scrollIntoView()}});

function apercu(x,m,r){
  const fam={sans:'Helvetica,Arial,sans-serif',serif:'Times New Roman,serif',mono:'Courier New,monospace'}[r.police]||(m.serif?'Times New Roman,serif':'Helvetica,Arial,sans-serif');
  const k=+r.taille,A=r.accent,S=r.side,noir='#1c232b';
  const clair=h=>[1,3,5].reduce((t,i,j)=>t+parseInt(h.slice(i,i+2),16)*[.299,.587,.114][j],0)<140?'#fff':noir;
  const rect=(a,b,w,h,c)=>{x.fillStyle=c;x.fillRect(a,b,w,h)};
  function txt(col,s,t,gras,c,centre){t*=k;x.font=(gras?'bold ':'')+t+'px '+fam;x.fillStyle=c||col.c;x.textAlign=centre?'center':'left';
    for(const para of String(s||'').split('\n')){let ligne='';
      for(const mot of para.split(' ').concat(null)){const essai=ligne?ligne+' '+mot:mot;
        if(mot!==null&&(!ligne||x.measureText(essai).width<=col.w)){ligne=essai;continue}
        if(ligne){x.fillText(ligne,centre?col.x+col.w/2:col.x,col.y+t,col.w);col.y+=t*1.35}ligne=mot}}}
  const col=(a,w,y,c)=>({x:a,w,y,c});
  const titre=(o,s,c)=>{o.y+=10;txt(o,s.toUpperCase(),11.5,true,c,m.center);rect(o.x,o.y+1,o.w,1,c);o.y+=9};
  const portrait=(a,y,t)=>{if(!image)return 0;const rond=r.forme==='auto'?m.round:r.forme==='rond',c=Math.min(image.width,image.height)/D.zoom;
    x.save();if(rond){x.beginPath();x.arc(a+t/2,y+t/2,t/2,0,7);x.clip()}
    x.drawImage(image,(image.width-c)*D.px,(image.height-c)*D.py,c,c,a,y,t,t);x.restore();return t+14};
  const contacts=[r.phone,r.email,r.address].filter(v=>v);
  const identite=(o,c,centre)=>{txt(o,r.name||'Alex Martin',24,true,c,centre);txt(o,r.title,13,false,c,centre);o.y+=6};
  const corps=o=>{if(r.summary){titre(o,C.profil,A);txt(o,r.summary,10,false,null,m.center)}
    for(const [cle,nom] of C.listes){if(!r[cle].length)continue;titre(o,nom,A);
      for(const [a,b,c,d] of r[cle]){if(m.timeline)rect(o.x-12,o.y+3,6,6,A);txt(o,a,11,true,null,m.center);
        txt(o,[b,c].filter(v=>v).join('  |  '),9.5,false,A,m.center);txt(o,d,10,false,null,m.center);o.y+=8}}};
  const extras=(o,c)=>{for(const [cle,nom] of C.zones)if(r[cle]){titre(o,nom,c);txt(o,r[cle],10,false,null,m.center)}};
  rect(0,0,595,842,'#fff');
  if(m.side){const g0=m.side==='left',e=m.fill?clair(S):noir,t=m.fill?e:A;
    if(m.fill)rect(g0?0:405,0,190,842,S);if(m.timeline)rect(0,0,10,842,A);
    const s=col(g0?24:427,144,36,e),p=col(g0?214:32,349,40,noir);s.y+=portrait(s.x+12,s.y,120);
    if(contacts.length){titre(s,'Contact',t);contacts.forEach(v=>txt(s,v,9.5))}extras(s,t);identite(p,A);corps(p)}
  else if(m.band){const e=clair(S),h=col(40,image?370:515,34,e);rect(0,0,595,180,S);identite(h,e);txt(h,contacts.join('  |  '),9.5);
    portrait(450,28,105);const o=col(40,515,190,noir);corps(o);extras(o,A)}
  else if(m.margin){const h=col(170,image?290:385,44,noir);identite(h,A);txt(h,contacts.join('  |  '),9.5);portrait(470,40,85);
    const o=col(170,385,Math.max(h.y,image?135:0)+14,noir);corps(o);extras(o,A)}
  else{const o=col(40,515,36,noir);o.y+=portrait(247,o.y,100);identite(o,A,true);txt(o,contacts.join('  |  '),9.5,false,null,true);corps(o);extras(o,A)}}
function dessiner(){const r=reponses();toiles.forEach((c,i)=>apercu(c.getContext('2d'),C.modeles[i],r))}
async function valider(n,b){
  if(!lire.name()){etat.textContent=C.nom_requis;etat.scrollIntoView({block:'center'});return}
  dessiner();g.querySelectorAll('button').forEach(e=>e.classList.toggle('choisi',e===b));
  sortie.value=JSON.stringify({design:n,...reponses()});sortie.hidden=false;sortie.select();
  let ok=false;try{await navigator.clipboard.writeText(sortie.value);ok=true}catch(e){try{ok=document.execCommand('copy')}catch(x){}}
  etat.textContent=ok?C.copie:C.copier;etat.scrollIntoView({block:'center'})}
toiles&&(D.photo_actuelle?voir(D.photo_actuelle):dessiner());
