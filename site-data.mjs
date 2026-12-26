// Pure functions of the page, tested with Node.
export const NAMES={cafe:'Café',cacao:'Cacao',platano:'Plátano',banano:'Banano',maiz:'Maíz',arroz:'Arroz',frijol:'Frijol',papa:'Papa',yuca:'Yuca',citricos:'Cítricos'};
export function parseProfile(text){
  let data;try{data=JSON.parse(text)}catch{throw Error('Los marcadores deben ser un objeto JSON, por ejemplo {"Ca0468": "C:C"}.')}
  if(!data||Array.isArray(data)||typeof data!=='object')throw Error('Los marcadores deben ser un objeto JSON.');
  const rows=Object.entries(data);if(!rows.length)throw Error('Escribe al menos un marcador.');
  for(const [k,v] of rows)if(typeof v!=='string')throw Error('El marcador '+k+' debe ser un texto como "A:G".');
  return data;
}
export function genomes(plastids,assemblies){
  const nuclear=assemblies.records.map(r=>({organism:r.organism,type:'Núcleo',id:r.accession,detail:[r.assembly_name,Object.values(r.cultivar_or_isolate??{}).join(', ')].filter(Boolean).join(' · '),status:r.assembly_status==='current'?'Vigente':'Retirado por la fuente',url:'https://www.ncbi.nlm.nih.gov/datasets/genome/'+encodeURIComponent(r.accession)+'/'}));
  const other=(assemblies.additional_external_reference??[]).map(r=>({organism:r.organism,type:'Núcleo',id:r.accession,detail:Object.values(r.cultivar_or_isolate??{}).join(', '),status:'Publicado',url:'https://doi.org/'+r.publication_doi}));
  const plastid=plastids.records.map(r=>({organism:r.organism,type:'Cloroplasto',id:r.accession,detail:r.base_count.toLocaleString('es-CL')+' pares de bases',status:'Secuencia incluida',url:'https://www.ncbi.nlm.nih.gov/nuccore/'+encodeURIComponent(r.accession)}));
  return [...plastid,...nuclear,...other].sort((a,b)=>a.organism.localeCompare(b.organism)||a.type.localeCompare(b.type));
}
export const forCrop=(sources,crop)=>sources.filter(s=>!crop||s.crops.includes('*')||s.crops.includes(crop));
