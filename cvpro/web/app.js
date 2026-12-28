'use strict';
const $ = s => document.querySelector(s);
let CONFIG, D;

async function api(url, corps, type = 'application/json') {
  const options = corps === undefined ? {} : {method:'POST', headers:{'Content-Type':type}, body:corps};
  const r = await fetch(url, options);
  if (!r.ok) throw new Error((await r.json()).erreur);
  return r;
}

/* ---------- formulaire ---------- */
function el(tag, props = {}, ...kids) {
  const e = Object.assign(document.createElement(tag), props);
  e.append(...kids); return e;
}
function field(label, obj, key, area) {
  const i = el(area ? 'textarea' : 'input', {value: obj[key] || ''});
  if (area) i.rows = 3;
  i.oninput = () => { obj[key] = i.value; refresh(); };
  return el('label', {}, label, i);
}
/* une case par élément ; enregistré comme avant, une ligne chacun */
function liste(titre, key) {
  const items = (D[key] || '').split('\n');
  const garder = () => { D[key] = items.join('\n'); };
  return el('div', {}, el('h2', {textContent:titre, style:'margin-top:18px'}),
    ...items.map((v, n) => el('div', {className:'ligne'},
      el('input', {value:v, ariaLabel:titre, oninput:e => { items[n] = e.target.value; garder(); refresh(); }}),
      el('button', {className:'sec', textContent:'✕', ariaLabel:'Supprimer', onclick:() => { items.splice(n, 1); garder(); buildForm(); refresh(); }}))),
    el('button', {className:'sec', textContent:'+ Ajouter', onclick:() => { items.push(''); garder(); buildForm(); }}));
}
function buildForm() {
  const f = $('#form'); f.textContent = '';
  f.append(el('h2', {textContent:'Informations'}), ...CONFIG.fields.map(([k, l, a]) => field(l, D, k, a)));
  for (const [k, [titre, noms]] of Object.entries(CONFIG.lists)) {
    f.append(el('h2', {textContent:titre, style:'margin-top:18px'}));
    D[k].forEach((r, n) => f.append(el('div', {className:'item'},
      ...noms.map((l, i) => field(l, r, i, i === 3)),
      el('button', {className:'sec', textContent:'Supprimer', onclick:() => { D[k].splice(n, 1); buildForm(); refresh(); }}))));
    f.append(el('button', {className:'sec', textContent:'+ Ajouter', onclick:() => { D[k].push(['','','','']); buildForm(); }}));
  }
  f.append(...CONFIG.areas.map(([k, l]) => liste(l, k)));
  document.querySelectorAll('[data-k]').forEach(i => {
    i.value = i.dataset.k === 'taille' ? (+D.taille).toFixed(1) : D[i.dataset.k];
    i.oninput = () => { D[i.dataset.k] = i.type === 'range' || i.dataset.k === 'taille' ? +i.value : i.value; refresh(); };
  });
  $('#designs').replaceChildren(...CONFIG.designs.map((d, n) => el('button', {
    textContent:d.n, className:n === D.design ? 'on' : '',
    onclick:() => { D.design = n; buildForm(); refresh(); }})));
}

/* ---------- photo ---------- */
$('#file').onchange = async e => {
  const file = e.target.files[0]; if (!file) return;
  try {
    D.photo = (await (await api('/api/photo', file, 'application/octet-stream')).json()).photo;
    refresh();
  } catch (err) { alert('Image illisible. Choisissez une photo JPG ou PNG.'); }
};

/* ---------- aperçu et téléchargements ---------- */
let timer, version = 0;
function refresh() {
  clearTimeout(timer);
  timer = setTimeout(async () => {
    const v = ++version;
    try {
      const {pages} = await (await api('/api/apercu', JSON.stringify(D))).json();
      if (v === version) $('#preview').replaceChildren(...pages.map((p, n) =>
        el('img', {src:'data:image/png;base64,' + p, alt:'Page ' + (n + 1)})));
    } catch (e) {
      if (v === version) $('#preview').textContent = 'Aperçu impossible : ' + e.message;
    }
  }, 250);
}
function save(blob, ext) {
  const name = 'CV ' + (D.name.replace(/[^\p{L}\p{N} _.-]/gu, '').trim() || 'sans nom') + '.' + ext;
  const a = el('a', {href:URL.createObjectURL(blob), download:name});
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
}
for (const [id, ext] of [['#pdf', 'pdf'], ['#word', 'docx'], ['#png', 'png']]) {
  $(id).onclick = async () => {
    try { save(await (await api('/api/export/' + ext, JSON.stringify(D))).blob(), ext); }
    catch (e) { console.error(e); alert('La création du fichier a échoué : ' + e.message); }
  };
}
$('#nophoto').onclick = () => { D.photo = ''; $('#file').value = ''; refresh(); };
$('#reset').onclick = () => {
  if (confirm('Effacer toutes les informations ?')) {
    D = structuredClone(CONFIG.vide); $('#file').value = ''; buildForm(); refresh();
  }
};

(async () => {
  try {
    CONFIG = await (await api('/api/config')).json();
    D = await (await api('/api/donnees')).json();
    buildForm(); refresh();
  } catch (e) { alert('Serveur injoignable : ' + e.message); }
})();
