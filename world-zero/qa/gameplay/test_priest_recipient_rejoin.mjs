import test from 'node:test'
import assert from 'node:assert/strict'
import { requireStaleRecipientConsent, requireClearedRecipientConsent } from './priest_aid_talent.mjs'
import { parseScenario } from './scenarios.mjs'

const before={identity:'1,2,-3,4',consent:592,leave:0,snapshot:0}
const after={...before,consent:530,leave:1}
test('real leave delta with live stale consent is required, not a timer or a swapped client',()=>{
  requireStaleRecipientConsent(before,after)
  for (const fault of [{identity:'1,2,-3,5'},{identity:''},{consent:0},{consent:null},
    {consent:593},{leave:0},{leave:2},{snapshot:null},{snapshot:1}]) {
    assert.throws(()=>requireStaleRecipientConsent(before,{...after,...fault}))
  }
  assert.throws(()=>requireStaleRecipientConsent({...before,snapshot:1},after))
})
test('new case is exclusive; historical Priest runner still selects only its old case',()=>{
  const mode='--priest-l4-recipient-rejoin-only'
  const legacy='--priest-l4-aid-talent-only'
  assert.equal(parseScenario(['fresh','receipt',mode]).priestRecipientRejoinOnly,true)
  assert.equal(parseScenario(['fresh','receipt',mode]).priestAidTalentOnly,false)
  assert.equal(parseScenario(['fresh','receipt',legacy]).priestRecipientRejoinOnly,false)
  assert.throws(()=>parseScenario(['fresh','receipt',legacy,mode]))
})

test('V2 admits naturally absent consent only with same-profile stale enrollment',()=>{
  const cleared={...after,consent:null}
  requireClearedRecipientConsent(before,cleared)
  assert.throws(()=>requireStaleRecipientConsent(before,cleared))
  for(const invalid of [after,{...cleared,consent:0},{...cleared,consent:undefined},
    {...cleared,identity:'1,2,-3,6'},{...cleared,leave:0},{...cleared,snapshot:1}])
    assert.throws(()=>requireClearedRecipientConsent(before,invalid))
  assert.throws(()=>requireClearedRecipientConsent({...before,consent:null},cleared))
})

test('V2 cleared-consent and V1 strict stale-positive modes are mutually exclusive',()=>{
  const base=['fresh','receipt'], v1='--priest-l4-recipient-rejoin-only', v2='--priest-l4-recipient-cleared-v2-only'
  assert.equal(parseScenario([...base,v2]).priestRecipientClearedOnly,true)
  assert.equal(parseScenario([...base,v2]).priestRecipientRejoinOnly,false)
  assert.equal(parseScenario([...base,v1]).priestRecipientClearedOnly,false)
  assert.throws(()=>parseScenario([...base,v1,v2]))
})
