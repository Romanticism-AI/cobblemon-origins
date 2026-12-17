import {strict as a} from 'node:assert';
import {readFileSync} from 'node:fs';
import {compileClass} from './canonical_class.mjs';
import {IDS} from './progression_registry.mjs';

let catalog=JSON.parse(readFileSync(process.argv[2],'utf8')),arrival=readFileSync(process.argv[3]);
let data=compileClass(catalog,arrival);
let fn=n=>data['data/origins_canonical_class/function/'+n+'.mcfunction'];
a.throws(()=>compileClass(catalog,Buffer.concat([arrival,Buffer.from(' ')])));
a.equal(Object.keys(data).filter(x=>x.includes('/adopt/')).length,5);
a.ok(fn('load').includes('set #armed owpa_gate 0'));
a.ok(fn('operator/disarm').includes('reset * owpa_request'));
a.ok(fn('scope').includes('if score @s owz_entry_safe matches 1.. run return 0'));
a.ok(fn('scope').includes('score @s owca_death matches 0'));
a.ok(fn('scope').includes('dimension minecraft:overworld'));
a.ok(fn('scope').includes('gamemode=adventure'));
for(const [i,realm,point] of [[1,'articuno','x=-1175.5,y=116,z=-501.5'],[2,'zapdos','x=672.5,y=79,z=290.5'],[3,'moltres','x=-895.5,y=104,z=673.5']]){
 let line=fn('court').split('\n').find(s=>s.includes('pad/'+realm));
 a.ok(line.includes('owz_realm matches '+i+' ')&&line.includes(point));
}
for(const [name,i] of Object.entries(IDS).filter(([,id]) => id !== IDS.Guardian)){
 let f=fn('adopt/'+i);
 a.ok(f.indexOf('function origins_canonical_class:court')<f.indexOf('set @s owzp_class'));
 a.ok(f.indexOf('owzc_class matches 1..')<f.indexOf('set @s owzp_class'));
 a.ok(f.includes('set @s owzp_class '+i)&&f.includes('set @s owpa_slot1 1'));
 a.ok(f.includes('Class chosen: '+name));
}
a.equal(fn('adopt/6'),undefined);
a.ok(!fn('menu').includes('[Guardian]') && !fn('menu').includes('owpa_pick set 6'));
a.ok(fn('input').includes('owpa_request matches 6 run return run tellraw'));
a.ok(!fn('input').includes('adopt/6'));
a.ok(fn('status').includes('owzp_class matches 6') && fn('status').includes('existing profile preserved'));
const caps=JSON.parse(data['origins-class-capabilities.json']);
a.deepEqual(caps.selectableRoleIds, {Warrior:1,Rogue:2,Hunter:3,Mage:4,Priest:5});
a.deepEqual(caps.reservedRoleIds, [6]);
a.deepEqual(caps.roleIds, IDS);
a.ok(fn('eligible/starter_slot_1').includes('owpa_home = @s owz_realm'));
a.ok(fn('eligible/starter_slot_1').includes('owpa_slot1 matches 1'));
let all=Object.values(data).join('\n');
for(const key of ['owzc_xp',' damage ','effect give',' summon ','spawnpokemon','loot give','function origins_zero:combat/'])a.ok(!all.includes(key),key);
a.ok(!fn('load').includes('set #armed owpa_gate 1'));
a.deepEqual(JSON.parse(data['data/origins_canonical_class/tags/function/profile_details.json']),
  {replace:false,values:['origins_canonical_class:profile/none']});
a.equal(fn('profile/none'),'return 0\n');
a.ok(fn('status').indexOf('eligible/starter_slot_1') < fn('status').indexOf('function #origins_canonical_class:profile_details'));
a.ok(!all.includes('origins_canonical_rift_ring:'),'class profile must remain standalone');
console.log('Five selectable base roles plus legacy Guardian preservation, three exact realm courts, reload/disarm, unsafe/foreign scope rejection, no combat state mutation.');
