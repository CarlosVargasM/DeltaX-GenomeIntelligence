import test from 'node:test';import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {parseProfile,genomes,forCrop} from '../site-data.mjs';
const read=async p=>JSON.parse(await readFile(new URL('../data/'+p,import.meta.url),'utf8'));
test('marker text is validated before the engine runs',()=>{assert.deepEqual(parseProfile('{"Ca0468":"C:C"}'),{Ca0468:'C:C'});for(const bad of ['','[]','{}','{"a":1}'])assert.throws(()=>parseProfile(bad))});
test('every reference appears once with its state',async()=>{const p=await read('references/chloroplast/manifest.json'),n=await read('references/nuclear/assemblies.json'),all=genomes(p,n);assert.equal(all.length,p.records.length+n.records.length+n.additional_external_reference.length);assert.equal(new Set(all.map(g=>g.id)).size,all.length);assert.equal(all.filter(g=>g.status==='Retirado por la fuente').length,n.records.filter(r=>r.assembly_status!=='current').length)});
test('a crop keeps the general sources',async()=>{const {sources}=await read('sources.json');assert.ok(forCrop(sources,'cafe').some(s=>s.crops.includes('*')));assert.equal(forCrop(sources,'').length,sources.length)});
