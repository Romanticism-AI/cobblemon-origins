import test from 'node:test';
import assert from 'node:assert/strict';
import {DISABLED,triggerOutcome} from './guardian_earned_slice.mjs';
const obj='owgb_order', value=1, insufficient='Bring three genuine Frostpine Timber';
const ack='Triggered [owgb_order] (set value to 1)';
test('requires the exact native acknowledgment and then the semantic refusal receipt',()=>{
  assert.equal(triggerOutcome([insufficient],obj,value,insufficient),'pending');
  assert.equal(triggerOutcome([ack],obj,value,insufficient),'pending-receipt');
  assert.equal(triggerOutcome([ack,insufficient],obj,value,insufficient),'accepted');
  assert.equal(triggerOutcome([ack,insufficient],obj,2,insufficient),'pending');
  assert.equal(triggerOutcome([ack,insufficient],'owgl_use',value,insufficient),'pending');
});
test('vanilla disabled is a distinct transport failure, not a domain refusal',()=>{
  assert.equal(triggerOutcome([DISABLED],obj,value,insufficient),'disabled');
  assert.equal(triggerOutcome([DISABLED],obj,value,DISABLED),'disabled');
  assert.equal(triggerOutcome([ack],obj,value,DISABLED),'unexpected-acceptance');
});
test('acknowledgment-only controls are valid but still objective and value matched',()=>{
  assert.equal(triggerOutcome(['Triggered'],obj,value),'pending');
  assert.equal(triggerOutcome([ack],obj,value),'accepted');
});
test('onsite selector circles remain on the exact certified Stillwing floor',async(t)=>{
  if(!process.env.GUARD_LINK_EXACT_PROOF) return t.skip('exact reviewed arrival proof not supplied');
  const {readFileSync}=await import('node:fs');
  const {createHash}=await import('node:crypto');
  const raw=readFileSync(process.env.GUARD_LINK_EXACT_PROOF);
  assert.equal(createHash('sha256').update(raw).digest('hex'),
    '3d3a3cb2f405d6c983b935a2a328b9cbfe88d4619c9c22c98e3a4b964ab52317');
  const court=JSON.parse(raw).realms.articuno;
  for(const [x,y,z] of [[-1175.5,116,-501.5],[-1174.5,116,-501.5]]){
    const pad=[Math.floor(x),y-1,Math.floor(z)];
    assert.ok(court.pad.some(entry=>pad.every((v,i)=>v===entry[i])));
    assert.ok(Math.hypot(x+1175.5,z+501.5)+.2<=1.25,
      'entire witness radius inside the narrowest bench scope');
    assert.equal(Math.floor(x-.2),Math.floor(x+.2));
    assert.equal(Math.floor(z-.2),Math.floor(z+.2));
  }
  assert.ok(!court.pad.some(([x,,z])=>x===-1173&&z===-502),'nearby nonpad must not qualify');
});
