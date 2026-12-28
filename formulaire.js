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
const toiles=C.modeles.map((m,n)=>{const b=$(g,'button',{type:'button',className:n===D.design?'choisi':'',onclick:()=>selectionner(n)});
  const c=$(b,'canvas',{width:595,height:842});$(b,'span',{textContent:m.n});return c});
const etat=$(f,'p',{role:'status'});
let modele=D.design;
function selectionner(n){modele=n;g.querySelectorAll('button').forEach((b,i)=>b.classList.toggle('choisi',i===n));
  lien.hidden=true;etat.textContent=''}
$(f,'button',{id:'generer',type:'button',textContent:C.generer,onclick:generer});
f.addEventListener('input',e=>{if(e.target!==p){lien.hidden=true;etat.textContent='';dessiner()}});
f.addEventListener('click',e=>{if(e.target.matches('fieldset button:not(.grille button)'))dessiner()});

function apercu(x,m,r,n=0){
  const H=842,P=n*H;let fin=0;
  const saut=(o,h)=>{const b=o.y%H;if(b+h>H-30)o.y+=H-b+30};
  const fam={sans:'Helvetica,Arial,sans-serif',serif:'Times New Roman,serif',mono:'Courier New,monospace'}[r.police]||(m.serif?'Times New Roman,serif':'Helvetica,Arial,sans-serif');
  const k=+r.taille,A=r.accent,S=r.side,noir='#1c232b';
  const clair=h=>[1,3,5].reduce((t,i,j)=>t+parseInt(h.slice(i,i+2),16)*[.299,.587,.114][j],0)<140?'#fff':noir;
  const rect=(a,b,w,h,c)=>{x.fillStyle=c;x.fillRect(a,b,w,h)};
  function txt(col,s,t,gras,c){t*=k;x.font=(gras?'bold ':'')+t+'px '+fam;x.fillStyle=c||col.c;x.textAlign='left';
    for(const para of String(s||'').split('\n')){let ligne='';
      for(const mot of para.split(' ').concat(null)){const essai=ligne?ligne+' '+mot:mot;
        if(mot!==null&&(!ligne||x.measureText(essai).width<=col.w)){ligne=essai;continue}
        if(ligne){saut(col,t*1.35);col.b=col.y+t;x.fillText(ligne,col.x,col.b,col.w);col.y+=t*1.35;fin=Math.max(fin,col.y)}ligne=mot}}}
  const col=(a,w,y,c)=>({x:a,w,y,c});
  const net=s=>s.trim().replace(/^[-–•* ]+/,'');
  const puce=(o,s,signe,t,gras)=>{if(!s.trim())return;saut(o,t*k*1.35);const y=o.y,x0=o.x,w=o.w;o.x+=11;o.w-=11;txt(o,s,t,gras);
    x.fillStyle=o.c;x.fillText(signe,x0+1,y+t*r.taille);o.x=x0;o.w=w};
  const teinte=(h,q)=>'#'+[1,3,5].map(i=>{const v=parseInt(h.slice(i,i+2),16);return Math.round(v+(255-v)*q).toString(16).padStart(2,'0')}).join('');
  const titre=(o,s,c)=>{o.y+=8;saut(o,60);
    if(m.bar){rect(o.x,o.y,o.w,20,teinte(A,.85));txt(col(o.x+8,o.w-16,o.y+2,noir),s.toUpperCase(),11.5,true);o.y+=28}
    else if(m.head){rect(o.x,o.y+1,4,14,A);const t=col(o.x+11,o.w-11,o.y,noir);txt(t,s,13,true);o.y=t.y+7}
    else{txt(o,s.toUpperCase(),11.5,true,c);rect(o.x,o.y+1,o.w,1,c);o.y+=9}};
  const portrait=(a,y,t)=>{if(!image)return 0;const rond=r.forme==='auto'?m.round:r.forme==='rond',c=Math.min(image.width,image.height)/D.zoom;
    x.save();if(rond){x.beginPath();x.arc(a+t/2,y+t/2,t/2,0,7);x.clip()}
    x.drawImage(image,(image.width-c)*D.px,(image.height-c)*D.py,c,c,a,y,t,t);x.restore();return t+14};
  const contacts=[r.phone,r.email,r.address].filter(v=>v);
  const identite=(o,c)=>{txt(o,r.name||'Alex Martin',24,true,c);txt(o,r.title,13,false,c);o.y+=6};
  const corps=o=>{if(r.summary){titre(o,C.profil,A);txt(o,r.summary,10)}
    for(const [cle,nom] of C.listes){if(!r[cle].length)continue;titre(o,nom,A);
      for(const [a,b,c,d] of r[cle]){const x0=o.x,w=o.w,q=m.timeline?14:11;
        saut(o,45);if(m.timeline){rect(x0,o.y+3,6,6,A);o.x=x0+q;o.w=w-q;txt(o,a,11,true)}else{puce(o,a,'•',11,true);o.x=x0+q;o.w=w-q}
        txt(o,[b,c].filter(v=>v).join('  |  '),9.5,false,A);for(const l of d.split('\n'))puce(o,net(l),'–',10);
        o.x=x0;o.w=w;o.y+=8}}};
  const extras=(o,c)=>{for(const [cle,nom] of C.zones)if(r[cle]){titre(o,nom,c);for(const l of r[cle].split('\n'))puce(o,net(l),'•',10)}};
  rect(0,P,595,H,'#fff');
  if(m.side){const g0=m.side==='left',e=m.fill?clair(S):noir,t=m.fill?e:A;
    if(m.fill)rect(g0?0:405,P,190,H,S);if(m.timeline)rect(0,P,10,H,A);
    const s=col(g0?24:427,144,36,e),p=col(g0?214:32,349,40,noir);s.y+=portrait(s.x+12,s.y,120);
    if(contacts.length){titre(s,'Contact',t);contacts.forEach(v=>txt(s,v,9.5))}extras(s,t);identite(p,A);corps(p)}
  else{const L=image?415:515;
    if(m.band||m.head){const F=m.band?S:teinte(A,.9),e=clair(F),h=col(m.head&&image?150:40,L,34,e);
      const mesure=()=>{identite(h,e);txt(h,contacts.join('  |  '),9.5)};mesure();
      const bas=Math.max(h.y+18,image?(m.band?160:146):0);rect(0,0,595,bas,F);h.y=34;mesure();
      portrait(m.band?450:40,28,m.band?105:92);const o=col(40,515,bas+10,noir);corps(o);extras(o,A)}
    else{rect(0,0,595,12,A);const h=col(40,L,40,noir);identite(h,noir);txt(h,contacts.join('  |  '),9.5);
      portrait(465,34,90);const y=Math.max(h.y,image?128:0)+8;rect(40,y,515,2,A);const o=col(40,515,y+8,noir);corps(o);extras(o,A)}}
  return Math.max(1,Math.ceil(fin/H))}
function dessiner(){const r=reponses();toiles.forEach((c,i)=>apercu(c.getContext('2d'),C.modeles[i],r))}
function pdf(pages,l,h){const o=[],blocs=['%PDF-1.4\n'],pos=[];let taille=9;
  const ajouter=(...c)=>{pos.push(taille);for(const b of [(pos.length)+' 0 obj\n',...c,'\nendobj\n']){blocs.push(b);taille+=b.length}};
  ajouter('<</Type/Catalog/Pages 2 0 R>>');
  ajouter('<</Type/Pages/Count '+pages.length+'/Kids['+pages.map((_,i)=>3+i*3+' 0 R').join(' ')+']>>');
  pages.forEach((img,i)=>{const n=3+i*3,dessin='q 595 0 0 842 0 0 cm /I Do Q';
    ajouter(`<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Resources<</XObject<</I ${n+2} 0 R>>>>/Contents ${n+1} 0 R>>`);
    ajouter(`<</Length ${dessin.length}>>stream\n${dessin}\nendstream`);
    ajouter(`<</Type/XObject/Subtype/Image/Width ${l}/Height ${h}/ColorSpace/DeviceRGB/BitsPerComponent 8/Filter/DCTDecode/Length ${img.length}>>stream\n`,img,'\nendstream')});
  blocs.push(`xref\n0 ${pos.length+1}\n0000000000 65535 f \n`+pos.map(p=>String(p).padStart(10,'0')+' 00000 n \n').join('')+
    `trailer<</Size ${pos.length+1}/Root 1 0 R>>\nstartxref\n${taille}\n%%EOF`);
  return new Blob(blocs,{type:'application/pdf'})}
const lien=$(f,'a',{className:'telecharger',hidden:true,textContent:C.telecharger});
function generer(){
  if(!lire.name()){etat.textContent=C.nom_requis;etat.scrollIntoView({block:'center'});return}
  const r=reponses(),c=Object.assign(document.createElement('canvas'),{width:1488,height:2105}),x=c.getContext('2d'),pages=[];
  let total=1;
  for(let n=0;n<total;n++){x.setTransform(2.5,0,0,2.5,0,-n*2105);total=apercu(x,C.modeles[modele],r,n);
    pages.push(Uint8Array.from(atob(c.toDataURL('image/jpeg',.92).split(',')[1]),v=>v.charCodeAt(0)))}
  lien.href=URL.createObjectURL(pdf(pages,c.width,c.height));lien.download='CV_'+(r.name.replace(/[^\p{L}\p{N}-]+/gu,'_')||'sans_nom')+'.pdf';
  lien.hidden=false;lien.click();lien.scrollIntoView({block:'center'})}
toiles&&(D.photo_actuelle?voir(D.photo_actuelle):dessiner());
