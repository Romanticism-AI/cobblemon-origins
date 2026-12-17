import { strict as a } from 'node:assert';
import { empty,record } from './faction_milestone.mjs';
const p='718f1e0a-4134-4dad-9359-be05a098ebca';
const q='4c632070-5518-49f1-bbc3-c5472a7baf03';
const o={site:'whiteout_roost',dimension:'minecraft:overworld',source:'native_guardian',engineKill:true,
 eggsInspected:true,attempt:'alpha-1',world:'fixture:world',guardianUuid:'b5213891-5f80-4eb3-89ab-553fa0e6be53',killer:p,
 party:[p,q].map(uuid=>({uuid,realm:'Articuno',alive:true,inside:true,contribution:true}))};
const base=empty(),next=record(base,'Articuno',o);
a.equal(next.accepted,true);a.notStrictEqual(next.ledger,base);
a.deepEqual(next.ledger.productionBonuses,{});
a.equal(record(next.ledger,'Articuno',o).accepted,false);
a.equal(record(next.ledger,'Articuno',{...o,attempt:'alpha-2'}).accepted,false);
a.equal(record(base,'Zapdos',o).accepted,false);
for(const invalid of [{source:'echo'},{engineKill:false},{eggsInspected:false},{party:[o.party[0]]},{party:[o.party[0],o.party[0]]},
  {party:[o.party[0],{...o.party[1],realm:'Moltres'}]},{party:[o.party[0],{...o.party[1],inside:false}]}]){
 a.equal(record(base,'Articuno',{...o,...invalid}).accepted,false);
}
console.log('PASS: native-only proof, two distinct eligible members, realm/payout isolation and no replay');
