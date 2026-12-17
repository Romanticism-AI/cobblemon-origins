/* Canonical class profile adoption; no combat effects, skills, XP source, or Bond. */
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { IDS, TALENT, SLOTS, registry } from './progression_registry.mjs';

const NS='origins_canonical_class', FN=NS+':';
const ALPHA_ROLES=Object.freeze(Object.entries(IDS).filter(([,id])=>id>=1&&id<=5));
const LEGACY_ROLE=IDS.Guardian;
const RESERVED='Guardian is reserved for private testing; choose one of the five Alpha classes.';
const SHA='3d3a3cb2f405d6c983b935a2a328b9cbfe88d4619c9c22c98e3a4b964ab52317';
const COURTS={
 articuno:[1,'Stillwing Sanctuary',[-1176,116,-502]],
 zapdos:[2,'Stormlee Sanctuary',[672,79,290]],
 moltres:[3,'Emberwell Sanctuary',[-896,104,673]],
};
const pin=b=>createHash('sha256').update(b).digest('hex');
const json=value=>JSON.stringify(value);
const msg=(text,color='aqua')=>'tellraw @s '+json({text,color});
const pf=(name)=>'function '+FN+name;
const set=(name,value)=>'scoreboard players set @s '+name+' '+value;
const deny=condition=>'execute unless '+condition+' run return 0';
const verify=(p)=>'function '+FN+p;

export function compileClass(source,arrivalBytes){
 registry(source);
 if (SLOTS[0]!==1) throw Error('starter slot must be the existing level-1 contract');
 if (pin(arrivalBytes)!==SHA) throw Error('require the exact canonical arrival proof');
 const w=JSON.parse(arrivalBytes);
 if (w.runtime_armed!==false||w.server_started!==false||w.client_verified!==false||w.canon!==true)
  throw Error('expected offline canonical room source');
 for (const [realm,[code,label,anchor]] of Object.entries(COURTS)) {
  const v=w.realms[realm];
  if (!v||v.code!==code||v.label!==label||json(v.anchor)!==json(anchor)||v.pad.length!==9||
       !/^[0-9a-f]{64}$/.test(v.source_sha256)) throw Error('arrival realm mismatch');
 }
 const p={};
 const fn=(k,...v)=>p['data/'+NS+'/function/'+k+'.mcfunction']=v.join('\n')+'\n';
 const obj=(k,v)=>p[k]=json(v)+'\n';
 obj('pack.mcmeta',{pack:{pack_format:48,description:'Private canonical class adoption (OFF)'}});
 for(const k of ['load','tick']) obj('data/minecraft/tags/function/'+k+'.json',{replace:false,values:[FN+k]});
 // Optional read-only pack contributions; a built-in harmless function keeps the class pack standalone.
 obj('data/'+NS+'/tags/function/profile_details.json',{replace:false,values:[FN+'profile/none']});
 fn('profile/none','return 0');
 obj('origins-class-capabilities.json',{sourceArrival:SHA,realms:w.realms,roleIds:IDS,selectableRoleIds:Object.fromEntries(ALPHA_ROLES),reservedRoleIds:[LEGACY_ROLE],
   unlock:{level:1,slot:1,executableEffects:false},nativeCombatVerified:false});
 const old=['class','lv','xp','pt','calc',...TALENT.map(n=>'t'+n)];
 fn('load',...old.map(n=>'scoreboard objectives add owzp_'+n+' dummy'),
  ...['gate','home','slot1','request','intro'].map(n=>'scoreboard objectives add owpa_'+n+' dummy'),
  'scoreboard objectives add owpa_pick trigger','scoreboard players set #armed owpa_gate 0',
  'scoreboard players reset * owpa_pick','scoreboard players reset * owpa_request');
 fn('operator/arm',deny('score #armed owca_gate matches 1'),'scoreboard players set #armed owpa_gate 1','return 1');
 fn('operator/disarm','scoreboard players set #armed owpa_gate 0',
  'scoreboard players reset * owpa_pick','scoreboard players reset * owpa_request','return 1');
 const base=[
  deny('score #armed owpa_gate matches 1'),deny('score #armed owca_gate matches 1'),
  deny('dimension minecraft:overworld'),deny('entity @s[type=minecraft:player,gamemode=adventure,nbt={DeathTime:0s}]'),
  deny('score @s owca_death matches 0'),deny('score @s owz_realm matches 1..3'),
  'execute if score @s owz_entry_safe matches 1.. run return 0',
 ];
 // Canonical arrival owns the realm and geometry. No local legacy #build state substitute.
 fn('scope',...base,'return 1');
 fn('court',deny(verify('scope')),
  ...Object.entries(COURTS).map(([realm,[code,,[x,y,z]]])=>
    'execute if score @s owz_realm matches '+code+' if entity @s[x='+(x+.5)+',y='+y+',z='+(z+.5)+',distance=..2] if function origins_canonical_arrival:pad/'+realm+' run return 1'),
  'return 0');
 fn('tick',deny('score #armed owpa_gate matches 1'),deny('score #armed owca_gate matches 1'),
  'execute as @a[gamemode=adventure,scores={owz_realm=1..3}] at @s run '+pf('player'));
 fn('player','execute if score @s owpa_pick matches 1.. run '+pf('input'),
  'execute if '+verify('court')+' run '+pf('desk'));
 fn('desk',deny(verify('court')),'scoreboard players enable @s owpa_pick',
  'execute unless score @s owpa_intro matches 1 run '+msg('Sanctuary class desk: /trigger owpa_pick set 10 to open the class menu.'),
  set('owpa_intro',1));
 fn('input','scoreboard players operation @s owpa_request = @s owpa_pick',set('owpa_pick',0),
  deny(verify('court')),
  'execute if score @s owpa_request matches 10 run return run '+pf('menu'),
  ...ALPHA_ROLES.map(([,i])=>'execute if score @s owpa_request matches '+i+' run return run '+pf('adopt/'+i)),
  'execute if score @s owpa_request matches '+LEGACY_ROLE+' run return run '+msg(RESERVED,'yellow'),
  'return 0');
 const options=[{text:'Choose a class at your sanctuary: ',color:'aqua'},
  ...ALPHA_ROLES.map(([name,i])=>({text:' ['+name+'] ',color:'gold',
   clickEvent:{action:'run_command',value:'/trigger owpa_pick set '+i}}))];
 fn('menu',deny(verify('court')),
  'execute if score @s owzp_class matches 1..6 run return run '+pf('status'),
  'tellraw @s '+json(options), msg('Your choice is permanent in this trial. Slot 1 unlocks at level 1; no combat effect is included.','gray'));
 for (const [name,i] of ALPHA_ROLES){
  fn('adopt/'+i,deny(verify('court')),deny('score @s owpa_request matches '+i),
   ...['owzp_class','owpa_home','owpa_slot1'].map(o=>'scoreboard players add @s '+o+' 0'),
   'execute unless score @s owzp_class matches 0 run return run '+msg('Your class is already bound.','yellow'),
   'execute if score @s owzc_class matches 1.. run return run '+msg('Your separate training profile is active. Use a fresh profile.','yellow'),
   deny('score @s owpa_home matches 0'),deny('score @s owpa_slot1 matches 0'),
   ...['owzp_lv','owzp_xp','owzp_pt',...TALENT.map(n=>'owzp_t'+n)].map(o=>'execute if score @s '+o+' matches 1.. run return 0'),
   set('owpa_request',0),set('owzp_lv',1),set('owzp_xp',0),set('owzp_pt',0),
   ...TALENT.map(n=>set('owzp_t'+n,0)),
   'scoreboard players operation @s owpa_home = @s owz_realm',set('owzp_class',i),set('owpa_slot1',1),
   msg('Class chosen: '+name+'. Level 1 · Starter slot 1 unlocked. Combat actions aren’t part of this trial.','green'),
   'return 1');
 }
 fn('eligible/starter_slot_1',deny(verify('scope')),deny('score @s owpa_home = @s owz_realm'),
  deny('score @s owzp_class matches 1..6'),deny('score @s owzp_lv matches 1..10'),
  deny('score @s owpa_slot1 matches 1'),'return 1');
 fn('status',deny(verify('eligible/starter_slot_1')),
  'execute if score @s owzp_class matches '+LEGACY_ROLE+' run '+msg('Guardian · Reserved legacy fixture; existing profile preserved.','yellow'),
  ...ALPHA_ROLES.map(([name,i])=>'execute if score @s owzp_class matches '+i+
   ' run '+msg(name+' · Starter slot 1 unlocked. No combat effect installed.')),
  'function #'+FN+'profile_details');
 return p;
}

if (process.argv[1]?.endsWith('/canonical_class.mjs')&&process.argv.length===4)
 process.stdout.write(json(compileClass(JSON.parse(readFileSync(process.argv[2],'utf8')),readFileSync(process.argv[3]))));
