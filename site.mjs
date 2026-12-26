import {NAMES,parseProfile,genomes,forCrop} from './site-data.mjs';
const $=id=>document.getElementById(id),PYODIDE='https://cdn.jsdelivr.net/pyodide/v314.0.8/full/',COFFEE='data/references/coffee/';
const read=async(url,kind='json')=>{const r=await fetch(url,{cache:'no-cache'});if(!r.ok)throw Error(url+': HTTP '+r.status);return r[kind]()};
const link=(text,href)=>{const a=document.createElement('a');a.textContent=text;a.href=href;a.rel='noopener noreferrer';return a};
function table(node,head,rows){
  const h=document.createElement('thead'),b=document.createElement('tbody'),tr=h.insertRow();
  head.forEach(([text,n])=>{const th=document.createElement('th');th.textContent=text;if(n)th.className='n';tr.append(th)});
  for(const row of rows){const line=b.insertRow();row.forEach((v,j)=>{const td=line.insertCell();if(v instanceof Node)td.append(v);else td.textContent=v;if(head[j][1])td.className='n'})}
  node.replaceChildren(h,b);
}
function say(text,error=false){$('status').textContent=text;$('status').className=error?'error':''}

// The comparison is genomeintel/coffee.py itself, run in the browser; it also verifies the panel digest.
async function engine(){
  const manifest=await read(COFFEE+'manifest.json');
  const [{loadPyodide},code,panel]=await Promise.all([import(PYODIDE+'pyodide.mjs'),read('genomeintel/coffee.py','text'),read(COFFEE+manifest.file,'arrayBuffer')]);
  const py=await loadPyodide({indexURL:PYODIDE});
  for(const dir of ['/app','/app/genomeintel','/app/panel'])py.FS.mkdir(dir);
  py.FS.writeFile('/app/genomeintel/__init__.py','');py.FS.writeFile('/app/genomeintel/coffee.py',code);
  py.FS.writeFile('/app/panel/manifest.json',JSON.stringify(manifest));py.FS.writeFile('/app/panel/'+manifest.file,new Uint8Array(panel));
  py.runPython(`
import sys, json
sys.path.insert(0, '/app')
from genomeintel.coffee import load_panel, rank
markers, rows = load_panel('/app/panel')
def examples():
    seen = {}
    for r in rows:
        if r['Variety'] not in seen and not r['_id_repeated']:
            seen[r['Variety']] = {'id': r['num'], 'profile': {m: r[m] for m in markers if r[m]}}
    return json.dumps(seen)
def compare(text, exclude):
    return json.dumps(rank(json.loads(text), markers, rows, exclude or None))
`);
  return {examples:()=>JSON.parse(py.globals.get('examples')()),compare:(profile,id)=>JSON.parse(py.globals.get('compare')(JSON.stringify(profile),id??'')),total:manifest.rows};
}
let motor,chosen=null;
function compare(){
  try{
    const r=motor.compare(parseProfile($('profile').value),chosen?.id);say(chosen?'La propia muestra del ejemplo se excluyó de la comparación.':'');
    if(!r.top_reference_samples.length){$('summary').textContent='Ningún marcador coincide con los del panel.';$('matches').replaceChildren();return}
    const best=r.top_reference_samples[0],p=(100*best.concordance).toLocaleString('es-CL',{maximumFractionDigits:1});
    $('summary').textContent='Mayor semejanza: '+r.top_variety_labels.join(', ')+'. Coinciden '+best.matches+' de '+best.compared+' marcadores ('+p+' %), entre '+r.candidates_compared.toLocaleString('es-CL')+' muestras de referencia.'+(r.top_variety_labels.length>1?' Hay empate: los marcadores no distinguen estas variedades.':'');
    table($('matches'),[['Muestra de referencia'],['Variedad'],['Coincidencias',1],['Diferencias',1]],r.top_reference_samples.map(x=>[x.sample_id+(x.raw_id_repeated?' (identificador repetido en la fuente)':''),x.variety_label,x.matches+' de '+x.compared,x.mismatches]));
  }catch(e){say(String(e.message).trim().split('\n').at(-1).replace(/^ValueError: /,'').replace(/^Unknown markers: /,'Marcadores que no están en el panel: ').replace(/^Unexpected WCR genotype call: /,'Valor no válido, se espera un par como A:G: '),true)}
}
$('compare').onclick=compare;$('profile').oninput=()=>{chosen=null;$('sample').value=''};
$('file').onchange=async e=>{const f=e.target.files[0];if(!f)return;$('profile').value=await f.text();chosen=null;$('sample').value='';if(motor)compare()};

read('data/sources.json').then(({sources})=>{
  const crops=[...new Set(sources.flatMap(s=>s.crops))].filter(c=>c!=='*').sort();$('crop').append(...crops.map(c=>new Option(NAMES[c]??c,c)));
  const show=()=>{const rows=forCrop(sources,$('crop').value);$('sourceCount').textContent=rows.length+' fuentes';table($('sources'),[['Fuente'],['Contenido'],['Nota']],rows.map(s=>[link(s.name,s.url),s.kinds.join(', ').replaceAll('_',' '),s.notes]))};
  $('crop').onchange=show;show();
}).catch(e=>{$('sourceCount').textContent='Fuentes no disponibles: '+e.message});
Promise.all([read('data/references/chloroplast/manifest.json'),read('data/references/nuclear/assemblies.json')]).then(([p,n])=>{
  const all=genomes(p,n);$('organism').append(...[...new Set(all.map(g=>g.organism))].map(o=>new Option(o,o)));
  const show=()=>{const rows=all.filter(g=>!$('organism').value||g.organism===$('organism').value);$('genomeCount').textContent=rows.length+' registros';table($('genomes'),[['Especie'],['Tipo'],['Registro'],['Detalle'],['Estado']],rows.map(g=>[g.organism,g.type,link(g.id,g.url),g.detail||'—',g.status]))};
  $('organism').onchange=show;show();
}).catch(e=>{$('genomeCount').textContent='Genomas no disponibles: '+e.message});
engine().then(m=>{
  motor=m;const examples=m.examples(),select=$('sample');
  select.replaceChildren(new Option('Elegir…',''),...Object.keys(examples).sort().map(v=>new Option(v,v)));select.disabled=false;$('compare').disabled=false;
  say('Motor listo · '+m.total.toLocaleString('es-CL')+' muestras de referencia verificadas.');
  select.onchange=()=>{chosen=examples[select.value]??null;if(chosen){$('profile').value=JSON.stringify(chosen.profile,null,1).replace(/\n\s*/g,' ');compare()}};
}).catch(e=>say('No se pudo preparar el motor: '+e.message,true));
