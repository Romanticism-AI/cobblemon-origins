import assert from 'node:assert/strict';
import {mkdtempSync,rmSync,existsSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {DatabaseSync} from 'node:sqlite';
import {profile,award,choose,save} from './progression_registry.mjs';
import {readV2,EXTENSION} from './private_base_talent_v2.mjs';
import {PrivateTalentLedger} from './private_talent_ledger.mjs';

const directory=mkdtempSync(join(tmpdir(),'origins-talent-'));
const db=join(directory,'talent.sqlite');
const world='10000000-0000-4000-a000-000000000001',account='10000000-0000-4000-a000-000000000002';
const target='10000000-0000-4000-a000-000000000003',other='10000000-0000-4000-a000-000000000004';
const proof=(source)=>ask=>({account:ask.account,world:ask.world,current:source,request:ask.request,operation:ask.operation,decision:ask.kind,
 authenticated:true,disposable:true,ledgerAuthority:true,fresh:true,noV2:true,xpFence:900});
const historic=[2,4,7,10].reduce((p,t)=>choose(p,t,'A'),award(profile('Warrior','Articuno','Normal'),45));
const legacy=save(historic);
let ledger=new PrivateTalentLedger(db);
assert.equal(ledger.migrate().status,'OFF');ledger.close();assert.equal(existsSync(db),false);
ledger=new PrivateTalentLedger(db,{enabled:true});
const migration={source:legacy,world,account,request:'migration',authority:proof(legacy)};
assert.equal(ledger.migrate({...migration,authority:()=>null}).status,'AUTHORITY_REFUSED');
assert.equal(ledger.inspect(world,account),null);
assert.equal(ledger.migrate(migration).status,'COMMITTED_MIGRATION');
assert.equal(ledger.migrate(migration).status,'ALREADY_COMMITTED');
const spend=(head,t,b='A',token='pick:'+t)=>{const r=readV2(head);return {source:head,world,account,request:{kind:'SPEND',seq:r.lastRequest+1,revision:r.revision,tier:t,branch:b,token},authority:proof(head)}};
let head=ledger.inspect(world,account);
assert.equal(ledger.apply(spend(head,9)).status,'LOCKED_OR_TAKEN');
const first=spend(head,3);
assert.equal(ledger.apply(first).status,'COMMITTED_LEDGER');
assert.equal(ledger.apply(first).status,'ALREADY_COMMITTED');
assert.equal(ledger.apply(spend(head,3,'B')).status,'TOKEN_CONFLICT');
assert.equal(ledger.apply(spend(head,5)).status,'HEAD_MOVED');
ledger.close();
ledger=new PrivateTalentLedger(db,{enabled:true});
assert.equal(readV2(ledger.inspect(world,account)).profile.points,4);
// Two independent handles observe the same revision. Native authority is evaluated
// before storage locking; a legitimate competing commit cannot be overwritten.
head=ledger.inspect(world,account);
const competing=new PrivateTalentLedger(db,{enabled:true});
const next=spend(head,5);
const stale=spend(head,5,'B','other:5');
assert.equal(ledger.apply({...stale,authority:ask=>{
 assert.equal(competing.apply(next).status,'COMMITTED_LEDGER');
 return proof(head)(ask);
}}).status,'HEAD_MOVED');
competing.close();
// Error after head UPDATE but before receipt INSERT must roll back the whole transaction.
head=ledger.inspect(world,account);
const injector=new DatabaseSync(db);
injector.exec("CREATE TRIGGER test_fault BEFORE INSERT ON transition BEGIN SELECT RAISE(ABORT,'injected receipt failure'); END");
assert.throws(()=>ledger.apply(spend(head,6)),/injected receipt failure/);
assert.equal(ledger.inspect(world,account),head);
injector.exec('DROP TRIGGER test_fault');injector.close();
for(const t of [6,8,9]) {
 head=ledger.inspect(world,account);assert.equal(ledger.apply(spend(head,t)).status,'COMMITTED_LEDGER');
}
head=ledger.inspect(world,account);
assert.equal(readV2(head).profile.points,0);
assert.equal(Object.keys(readV2(head).profile.choices).length,9);
assert.equal(ledger.inspect(world,other),null);
const row=EXTENSION.Warrior[3], event={account,world,revision:readV2(head).revision,target,tier:3,skill:row.skill,phase:row.phase,token:'action:one',practice:false,scripted:false,pvp:false,tick:100};
const actionProof=(e)=>({event:e,current:head,authenticated:true,disposable:true,admittedPvE:true,freshSingleBaseClassAction:true,
 facts:Object.fromEntries(row.A.facts.map(x=>[x,true]))});
assert.equal(ledger.claim({source:head,event,authority:()=>null}).status,'AUTHORITY_REFUSED');
const claimed=ledger.claim({source:head,event,authority:()=>actionProof(event)});
assert.equal(claimed.status,'CLAIMED_PROPOSAL_ONLY');assert.equal(claimed.nativeWriterAuthorized,false);
ledger.close();ledger=new PrivateTalentLedger(db,{enabled:true});
assert.equal(ledger.claim({source:head,event,authority:()=>actionProof(event)}).status,'ALREADY_CLAIMED');
const modified={...event,tick:101};
assert.equal(ledger.claim({source:head,event:modified,authority:()=>actionProof(modified)}).status,'ACTION_CONFLICT');
ledger.close();
const raw=new DatabaseSync(db);raw.prepare("UPDATE state SET digest='forged' WHERE world=? AND account=?").run(world,account);raw.close();
ledger=new PrivateTalentLedger(db,{enabled:true});
assert.throws(()=>ledger.inspect(world,account),/corrupted/);ledger.close();
rmSync(directory,{recursive:true,force:true});
console.log('PASS durable talent migration, nine point conservation, exact CAS replay/foreign controls, one proposed action and reopen/tamper; no native effect writer');
