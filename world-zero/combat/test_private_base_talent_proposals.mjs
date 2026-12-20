import assert from 'node:assert/strict';
import { PROPOSALS, PRACTICE_ONLY, auditProposal, resolveCandidate } from './private_base_talent_proposals.mjs';
import { award, choose, profile, save } from './progression_registry.mjs';

assert.deepEqual(auditProposal(),{selectableRoles:5,reservedGuardian:false,rows:15,choices:30,knownPractice:5,
canonicalSpendable:4,unspentAtCap:5,activated:false});
let done=0;
const make=(role,tier,variant)=>({actor:'test:owner',target:'test:target',role,tier,id:'test:unique',
 scope:{},tick:781,practice:false,scripted:false,pvp:false,profile:variant.profile,phase:variant.phase});
for(const [role, tiers] of Object.entries(PROPOSALS)){
 for(const [level, row] of Object.entries(tiers)){
  const tier=Number(level);
  for(const [i,variant] of row.entries()){
   const branch=i===0?'A':'B';
   const p=choose(award(profile(role,'Articuno','Normal'),45),tier,branch);
   const saved=save(p), e=make(role,tier,variant), facts=Object.fromEntries(variant.tests.map(k=>[k,true]));
   const receipt=(event=e,snapshot=saved)=>({event,profileSnapshot:snapshot,scope:event.scope,authenticated:true,admittedPvE:true,
    currentLedger:true,proposedActionOnly:true,facts});
   const run=(edits={})=>resolveCandidate({enabled:true,profileSnapshot:saved,event:e,exactAuthority:()=>receipt(),...edits});
   assert.equal(run({enabled:false}).status,'OFF');
   assert.equal(run({exactAuthority:null}).status,'AUTHORITY_MISSING');
   assert.equal(run({exactAuthority:()=>{throw Error('host down')}}).status,'AUTHORITY_REFUSED');
   assert.equal(run({exactAuthority:()=>({...receipt(),authenticated:false})}).status,'AUTHORITY_REFUSED');
   assert.equal(run({exactAuthority:()=>({...receipt(),currentLedger:false})}).status,'AUTHORITY_REFUSED');
   assert.equal(run({exactAuthority:()=>({...receipt(),proposedActionOnly:false})}).status,'AUTHORITY_REFUSED');
   assert.equal(run({exactAuthority:()=>({...receipt(),event:{...e}})}).status,'AUTHORITY_REFUSED');
   assert.equal(run({event:{...e,pvp:true}}).status,'BAD_SCOPE');
   assert.equal(run({event:{...e,scripted:true}}).status,'BAD_SCOPE');
   assert.equal(run({event:{...e,practice:true}}).status,'BAD_SCOPE');
   assert.equal(run({event:{...e,phase:'wrong'}}).status,'WRONG_ACTION');
   assert.equal(run({event:Object.assign(Object.create({actor:e.actor}),{...e,actor:undefined})}).status,'BAD_SCOPE');
   assert.equal(run({exactAuthority:()=>({...receipt(),scope:{}})}).status,'AUTHORITY_REFUSED');
   for(const test of variant.tests){
    assert.equal(run({exactAuthority:()=>({...receipt(),facts:{...facts,[test]:false}})}).status,'CONDITION_FAILED');
    assert.equal(run({exactAuthority:()=>({...receipt(),facts:{...facts,[test]:'true'}})}).status,'CONDITION_FAILED');
   }
   let out=run();
   assert.equal(out.status,'PROPOSED_ONLY');
   assert.equal(out.plan.name,variant.name);
   assert.equal(out.plan.op,variant.op);
   assert.equal(out.plan.amount,variant.amount);
   assert.equal(typeof out.plan.clamp,'string');
   const e2={...e};
   assert.equal(run({event:e2,exactAuthority:()=>{e2.pvp=true;return receipt(e2)}}).status,'STALE_DURING_RESOLUTION');
   assert.equal(out.plan.branch,branch);
   assert.equal(out.banked,8);
   assert.equal(out.plan.actor,e.actor);
   const ownerOps=['move_pct_for_30t','guard_first_hit_pct_for_40t','shorten_recovery_ticks','reduce_windup_ticks','reduce_hit_pct'];
   assert.equal(out.plan.target,(ownerOps.includes(variant.op)||role==='Warrior'&&variant.op==='shorten_ordinary_slow_ticks')?e.actor:e.target);
   assert(Object.isFrozen(out)&&Object.isFrozen(out.plan));
   assert.equal(save(p),saved);
   assert.equal(run({profileSnapshot:save(award(profile(role,'Articuno','Normal'),45))}).status,'UNSELECTED');
   assert.equal(run({profileSnapshot:save(profile(role,'Articuno','Normal'))}).status,'LOCKED');
   assert.equal(run({profileSnapshot:save({...p,points:9})}).status,'BAD_LEDGER');
   assert.equal(run({profileSnapshot:save({...p,choices:{...p.choices,3:'A'},points:7})}).status,'BAD_LEDGER');
   done++;
  }
 }
 const tier=PRACTICE_ONLY[role][0], p=choose(award(profile(role,'Zapdos','Fire'),45),tier,'A');
 const e=make(role,tier,{profile:'placeholder',phase:'placeholder'});
 assert.equal(resolveCandidate({enabled:true,profileSnapshot:save(p),event:e,exactAuthority:()=>{throw Error('do not consult')}})
   .status,'UNCHANGED_PRACTICE_ONLY');
}
assert.equal(resolveCandidate({enabled:true,profileSnapshot:save(profile('Guardian','Moltres','Rock')),event:{},exactAuthority:()=>({})}).status,
 'ROLE_RESERVED');
assert.equal(done,30);
console.log('PASS 30 base-class review proposals; 5 legacy practice pairs isolated; 5 Lv10 points still banked');
