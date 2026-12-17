import { strict as a } from 'node:assert';
import { readFileSync } from 'node:fs';
import { compile } from './class_gate.mjs';
const source=JSON.parse(readFileSync(process.argv[2],'utf8'));
const world=JSON.parse(readFileSync(process.argv[3],'utf8'));
const files=compile(source,world), head='data/origins_zero/function/progression/';
a.ok(files[head+'tick.mcfunction'].includes('owz_realm=1'));
a.ok(files[head+'tick.mcfunction'].includes('if dimension minecraft:overworld'));
a.equal(Object.keys(files).filter(x=>x.startsWith(head+'request/')).length,6);
for(const i of [1,2,3,4,5,6]){
 const r=files[head+'request/'+i+'.mcfunction'];
 a.ok(r.indexOf('distance=..4') < r.indexOf('/class/'+i));
 a.ok(r.includes('execute unless score @s owzp_class matches 0'));
 a.ok(r.indexOf('owzc_class matches 1..') < r.indexOf('/class/'+i));
}
a.throws(()=>compile(source,{...world,realms:{articuno:{status:'planned'}}}));
a.ok(!Object.values(files).some(s=>s.includes('spawnpokemon')));
console.log('PASS: six real profile requests, location scope, no reselect, training exclusion, dormant rejection, no species spawn');
