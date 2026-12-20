import assert from 'node:assert/strict';
import { award, choose, profile, save } from './progression_registry.mjs';
import { auditV2, EXTENSION, migratePrivate, prepareV2, readV2, resolveExtraV2, V2_NODES,V2_REQUIRES } from './private_base_talent_v2.mjs';
const world='10000000-0000-4000-a000-000000000001', account='10000000-0000-4000-a000-000000000002',
 target='10000000-0000-4000-a000-000000000003';
const foreign='10000000-0000-4000-a000-000000000004';
assert.deepEqual(auditV2(),{roles:5,newPairs:25,newChoices:50,historicPairs:4,earnAtLevel1:0,maxSpendAt10:9,native:false});
const base=(role='Warrior')=>profile(role,'Articuno','Normal');
const historic=(role='Warrior')=>[2,4,7,10].reduce((p,t)=>choose(p,t,t===4?'B':'A'),award(base(role),45));
const auth=(src)=>(a)=>({account:a.account,world:a.world,current:src,request:a.request,operation:a.operation,decision:a.kind,
authenticated:true,disposable:true,ledgerAuthority:true,fresh:true,noV2:true,xpFence:900});
function migrate(p,override={}){
 const source=save(p);
 return migratePrivate({enabled:true,source,world,account,request:'test:migration',authority:auth(source),...override});
}
function change(source,request,override={}){
 return prepareV2({enabled:true,source,world,account,request,authority:auth(source),...override});
}
function spend(source,t,b='A',override={}){
 const r=readV2(source);
 return change(source,{kind:'SPEND',seq:r.lastRequest+1,revision:r.revision,token:'test:spend',tier:t,branch:b},override);
}
assert.equal(migratePrivate().status,'OFF');
assert.equal(prepareV2().status,'OFF');
assert.equal(resolveExtraV2().status,'OFF');
assert.equal(migrate(base()).status,'PROPOSED_MIGRATION');
assert.throws(()=>readV2(save(base())));
assert.equal(readV2(migrate(base()).next).profile.points,0);
assert.equal(migrate(base('Guardian')).status,'BAD_V1_LEDGER');
assert.equal(migrate({...historic(),uuid:foreign}).status,'BAD_V1_LEDGER');
assert.equal(migrate({...historic(),points:9}).status,'BAD_V1_LEDGER');
assert.equal(migrate({...historic(),choices:{...historic().choices,3:'A'},points:4}).status,'BAD_V1_LEDGER');
const old=save(historic());
assert.equal(migrate(historic(),{authority:a=>({...auth(old)(a),noV2:false})}).status,'AUTHORITY_REFUSED');
assert.equal(migrate(historic(),{authority:a=>({...auth(old)(a),xpFence:0})}).status,'AUTHORITY_REFUSED');
assert.equal(migrate(historic(),{authority:a=>({...auth(old)(a),current:'wrong'})}).status,'AUTHORITY_REFUSED');
const newWar=migrate(historic());
assert.equal(migratePrivate({enabled:true,source:newWar.next,world,account,request:'t',authority:auth(newWar.next)}).status,'BAD_V1_LEDGER');
assert.equal(newWar.expected,old);
assert.equal(readV2(newWar.next).lastXpEpoch,900);
assert.equal(readV2(newWar.next).profile.points,5);
assert.deepEqual(readV2(newWar.next).profile.choices,historic().choices);
assert.deepEqual(V2_NODES,[2,3,4,5,6,7,8,9,10]);
assert.deepEqual(V2_REQUIRES,{3:2,5:4,6:5,8:7,9:8});
assert.equal(spend(newWar.next,6).status,'LOCKED_OR_TAKEN');
assert.equal(spend(newWar.next,9).status,'LOCKED_OR_TAKEN');
assert.equal(spend(newWar.next,4).status,'LOCKED_OR_TAKEN');
assert.equal(spend(newWar.next,3,'A',{account:foreign}).status,'BAD_SCOPE');
const bad={...readV2(newWar.next),profile:{...readV2(newWar.next).profile,choices:{...historic().choices,6:'A'},points:4}};
assert.throws(()=>readV2(JSON.stringify(bad)));
const q={kind:'SPEND',seq:1,revision:0,token:'test:q',tier:3,branch:'A'};
const one=change(newWar.next,q);
assert.equal(one.status,'PROPOSED_SPEND');
assert.equal(change(one.next,q).status,'STALE_REQUEST');
assert.equal(change(one.next,{...q,seq:2}).status,'STALE_REQUEST');
assert.equal(change(one.next,{...q,seq:2,revision:1,branch:'B'}).status,'LOCKED_OR_TAKEN');
assert.equal(change(one.next,{kind:'RESPEC',seq:2,revision:1,token:'test:forbid'}).status,'NO_RESPEC_OR_OTHER_WRITER');
assert.equal(change(newWar.next,q,{authority:a=>({...auth(newWar.next)(a),operation:{...a.operation}})}).status,'AUTHORITY_REFUSED');
assert.equal(change(newWar.next,q,{authority:a=>{q.branch='B';return auth(newWar.next)(a);}}).status,'STALE_DURING_AUTHORITY');
q.branch='A';
let pre=migrate(award(base(),1)).next;
const credit={kind:'EXACT_XP_CREDIT',seq:2,revision:0,token:'test:credit',epoch:901,delta:2};
assert.equal(change(pre,{...credit,epoch:900}).status,'BAD_XP_REQUEST');
const paid=change(pre,credit);
assert.equal(paid.status,'PROPOSED_CREDIT');
assert.equal(readV2(paid.next).profile.level,3);
assert.equal(readV2(paid.next).profile.points,2);
assert.equal(change(paid.next,{...credit,seq:3,revision:1}).status,'BAD_XP_REQUEST');
assert.equal(spend(paid.next,3).status,'LOCKED_OR_TAKEN');
assert.equal(spend(spend(paid.next,2).next,3).status,'PROPOSED_SPEND');
let sampled=0;
for(const role of Object.keys(EXTENSION)){
 for(const b of ['A','B']){
  let text=migrate(historic(role)).next;
  for(const t of [3,5,6,8,9]){
   const out=spend(text,t,b);assert.equal(out.expected,text);assert.equal(out.status,'PROPOSED_SPEND');text=out.next;
   const r=readV2(text), row=EXTENSION[role][t], v=row[b];
   const event={account,world,revision:r.revision,target,tier:t,skill:row.skill,phase:row.phase,token:'test:event',tick:1,
       practice:false,scripted:false,pvp:false};
   const facts=Object.fromEntries(v.facts.map(x=>[x,true]));
   const receipt=()=>({event,current:text,authenticated:true,disposable:true,admittedPvE:true,freshSingleBaseClassAction:true,facts});
   const run=(patch={})=>resolveExtraV2({enabled:true,source:text,event,authority:receipt,...patch});
   assert.equal(run().status,'PROPOSED_ONLY');
   assert.equal(run().plan.amount,v.amount);
   assert.equal(run().plan.talent,v.name);
   assert.equal(run().plan.recipient,['guard','pace','recovery','windup'].includes(v.op)?account:target);
   for(const x of v.facts)assert.equal(run({authority:()=>({...receipt(),facts:{...facts,[x]:false}})}).status,'CONDITION_FAILED');
   for(const bad of [{practice:true},{pvp:true},{scripted:true},{world:foreign},{revision:0},{account:foreign}])
     assert.equal(run({event:{...event,...bad}}).status,'BAD_SCOPE');
   assert.equal(run({event:{...event,tier:2}}).status,'LEGACY_UNCHANGED');
   assert.equal(run({event:{...event,phase:'wrong'}}).status,'WRONG_ACTION');
   assert.equal(run({authority:()=>({...receipt(),freshSingleBaseClassAction:false})}).status,'AUTHORITY_REFUSED');
   sampled++;
  }
  const final=readV2(text).profile;
  assert.equal(final.points,0);
  assert.equal(Object.keys(final.choices).length,9);
  for(const t of [2,4,7,10])assert.equal(final.choices[t],historic(role).choices[t]);
 }
}
assert.equal(sampled,50);
console.log('PASS all 50 proposals, nine choices consume exact nine points, legacy selections and XP fences preserved; no write');
