import * as rules from './future_encounter_profiles.mjs';
import {readFileSync} from 'node:fs';
export function tests(catalog,data,assert){
 const planned=rules.plan(data,catalog);
 assert(planned.length===2&&planned.every(p=>p.action==='NO_LIVE_SPAWN'),'planned activation leak');
 const p=data.profiles[0], sha='ab'.repeat(32), copy=x=>JSON.parse(JSON.stringify(x));
 const box={min_x:400,max_x:420,min_z:400,max_z:420};
 const staged={stage:'private_candidate',realm:p.realm,dimension:'minecraft:overworld',terrain_sha256:sha,world_scope:box,anchors:[[409,70,410]]};
 const geo={sha256:sha,realmScopes:{Zapdos:{min_x:370,max_x:460,min_z:370,max_z:460}},protectedScopes:[{min_x:120,max_x:180,min_z:90,max_z:140}],safeDryAt:(x,y,z)=>x===409&&y===70&&z===410};
 assert(rules.validatePlacement(p,staged,geo,catalog).live===false,'candidate activates runtime');
 function deny(fn){try{fn()}catch{return}throw Error('unsafe case allowed')}
 const edited=copy(data);edited.profiles[0].status='built';deny(()=>rules.plan(edited,catalog));
 const invalid=copy(data);invalid.profiles[0].species[0].id='graveler';deny(()=>rules.plan(invalid,catalog));
 const placed=copy(data);placed.profiles[0].world_scope=box;deny(()=>rules.plan(placed,catalog));
 deny(()=>rules.validatePlacement(p,{...staged,realm:'Moltres'},geo,catalog));
 deny(()=>rules.validatePlacement(p,{...staged,dimension:'minecraft:the_nether'},geo,catalog));
 deny(()=>rules.validatePlacement(p,{...staged,anchors:[[409,70,411]]},geo,catalog));
 deny(()=>rules.validatePlacement(p,staged,{...geo,protectedScopes:[box]},catalog));
 deny(()=>rules.validatePlacement(p,staged,{...geo,sha256:'cd'.repeat(32)},catalog));
 deny(()=>rules.validatePlacement(p,staged,{...geo,realmScopes:{Articuno:geo.realmScopes.Zapdos}},catalog));
 return 'PASS: planned profiles inert; 2 proper roots per faction; private-only positions; 9 rejection gates';
}
if(process.argv[2])console.log(tests(JSON.parse(readFileSync(process.argv[2],'utf8')),JSON.parse(readFileSync(new URL('./zapdos-moltres-stage1.json',import.meta.url),'utf8')),(b,msg)=>{if(!b)throw Error(msg)}));
