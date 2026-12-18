/* Dry-only. No subprocess, server writes, client, EULA or installation. */
import {readFileSync,readdirSync,lstatSync} from 'node:fs';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {verifyWaterworks} from './waterworks_native.mjs';

const [source, optional]=process.argv.slice(2);
assert.equal(process.argv.length,4,'usage: cinderline_apron_lifecycle_preflight.mjs VERIFIED_TWELVE_DRY_STAGE EXACT_OPTIONAL_ZIP');
assert.ok(lstatSync(source).isDirectory(),'Pristine cassette must be a regular directory');
const hash=b=>createHash('sha256').update(b).digest('hex');
const exists=name=>{
  try { lstatSync(join(source,name)); return true; }
  catch(e) { if(e.code==='ENOENT') return false; throw e; }
};
function read(n) {
  const parts=n.split('/');
  for (let i=1;i<parts.length;i++) list(parts.slice(0,i).join('/'));
  const p=join(source,n); assert.ok(lstatSync(p).isFile(), 'Not a regular file: '+n);
  return readFileSync(p);
}
function list(n) {
  const p=join(source,n); assert.ok(lstatSync(p).isDirectory(), 'Not a regular directory: '+n);
  return readdirSync(p);
}
const world='ORIGINS-Private-Rehearsal';
for(const n of ['eula.txt','logs','mods','versions','libraries','config', 'ops.json',
  ...['entities','playerdata','session.lock','DIM1','DIM-1'].map(x=>world+'/'+x)]) {
  assert.equal(exists(n),false,'Dirty fixture: '+n);
}
const m=verifyWaterworks({selected:true,rootHash:read('source.sha256').toString().trim(),world,exists,read,list});
assert.equal(m.regions['region/r.-4.2.mca'],'ad84c2540e9aced5d3260215b0e9c6701087b9e8961056693e921799a2bad1db');
assert.equal(Object.keys(m.packs).length,18);
assert.ok(lstatSync(optional).isFile());
const pack=hash(readFileSync(optional));
assert.equal(pack,'62c44cc12bc7c1e2ef5add0cd20523eaa034c2b98846b494e17c1fab403f91ac');
const properties=read('server.properties');
assert.equal(hash(properties),'c57d5374401d2763d42b1c4221dec695ab70eeeefeeace50cdd5d4d82eb92d54','exact sealed properties');
const props=new Map(properties.toString().trim().split('\n').map(s=>s.split('=')));
for(const [k,v] of Object.entries({'server-ip':'127.0.0.1','online-mode':'true','white-list':'true',
   'enforce-whitelist':'true','enforce-secure-profile':'true','enable-command-block':'false',
   'enable-rcon':'false','enable-query':'false','level-name':world})) assert.equal(props.get(k),v,k);
assert.deepEqual(JSON.parse(read('whitelist.json')),[]);

const E='execute in minecraft:overworld positioned -1786.002 91.27 1254.5';
const FN='origins_cinderline_apron_private';
const OWNER='origins.cinderline.apron.v1.91bc';
const select=n=>'@e[tag='+n+',distance=..8]';
const authored='@e[type=minecraft:text_display,tag='+OWNER+',distance=..0.012,nbt={UUID:[I;-1849941547,-1126216975,-1965264229,-1833847974]}]';
const readOnlyAuthored=authored.replace('distance=..0.012,','distance=..0.012,limit=1,');
assert.ok(!authored.includes('limit=') && readOnlyAuthored.replace('limit=1,','')===authored);
const id='46ae9a74-7cf0-4121-8035-e0ed70734b06';
const marker='qa.cinderline.negative.46ae';
const uuid='[I;'+id.replaceAll('-','').match(/.{8}/g).map(x=>Number.parseInt(x,16)|0).join(',')+']';
const markerSel='@e[type=minecraft:marker,tag='+marker+',distance=..0.012,nbt={UUID:'+uuid+'}]';
const count=(sel,n)=>({command:E+' if entity '+sel, expectCount:n});
const witness=Object.entries({
 Pos:'[-1786.002d,91.27d,1254.5d]', Rotation:'[90.0f,0.0f]', UUID:'[I;-1849941547,-1126216975,-1965264229,-1833847974]',
 billboard:'"fixed"',alignment:'"center"',background:'0', view_range:'0.25f',
}).map(([field,value])=>({command:`${E} if data entity ${readOnlyAuthored} {${field}:${value}} run say QA_CINDERLINE_${field}_OK`,
  expectExactServerWitness:'QA_CINDERLINE_'+field+'_OK'}));
const words={command:E+' run data get entity '+readOnlyAuthored+' text',
  expectSemanticText:'CINDERLINE\nQUARRY\n< UPHILL',expectColor:'#272521',
  verification:'Require exactly one result from the selected UUID. Decode its SNBT string and JSON text component; compare all visible text and color, not whole raw SNBT ordering.'};
assert.equal(m.geometry,'83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856');
console.log(JSON.stringify({
 schema:'origins/cinderline-apron-disposable-dry-plan/1', dryOnly:true, serverStarted:false,
 terrain:m.geometry, allTerrainRegions:Object.keys(m.regions).length, canonicalPacks:Object.keys(m.packs).length, exactCandidate:pack,
 preconditions:['Separate explicit runtime approval and EULA; sole game slot','Fresh disposable copy; no marker or label pack in source',
  'Copy only this candidate into disposable datapacks before boot','Vanilla 1.21.1 online/secure/enforced empty whitelist; no player or graphics test',
  'Load only Cinderline anchor diagnostic chunk via marked forceload; verify list returns zero players throughout',
  'Require exact stock calcite and west air before invoking any mutator, plus exact enabled canonical packs + candidate'],
 phases:[
  {command:'execute in minecraft:overworld run forceload add -1786 1254',verifyOwnTicket:true},
  {command:E+' if loaded -1786 91 1254 if block -1786 91 1254 minecraft:calcite if block -1787 91 1254 minecraft:air run say QA_CINDERLINE_ANCHOR_OK',expectExactServerWitness:'QA_CINDERLINE_ANCHOR_OK'},
  count(select(OWNER),0),count(select(marker),0),
  {command:E+' run summon minecraft:marker ~ ~ ~ {UUID:'+uuid+',Tags:["'+marker+'"]}',scope:'only disposable independent native sentinel'},
  count(markerSel,1),
  {command:'function '+FN+':place'},count(select(OWNER),1),count(authored,1),...witness,words,
  {command:'function '+FN+':place'},count(select(OWNER),1),count(authored,1),...witness,words,
  {command:'function '+FN+':remove'},count(select(OWNER),0),count(markerSel,1),
  {command:'execute in minecraft:overworld run forceload remove -1786 1254',verifyOwnTicketCleared:true},
  {command:'list',requireZeroJoined:true},
  {command:'stop',requireAllDimensionsSavedAndExit0:true}
 ],
 postSave:'While the process is confirmed stopped, run cinderline_apron_saved_entities.py on this saved disposable WORLD folder only. Require marker persisted once with exact UUID/position and zero leaked label tags/UUIDs; do not delete the marker before the save proof. Then discard isolated clone.'
},null,2));
