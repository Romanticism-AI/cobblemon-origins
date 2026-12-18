import test from 'node:test'
import assert from 'node:assert/strict'
import { compareImpact } from './warrior_impact.mjs'
import { parseScenario } from './scenarios.mjs'
const row=(phase,after,resistanceAtImpact)=>({phase,before:20,after,resistanceAtImpact,
  reviewedGroundedLanding:true,airborneObserved:true,armorSlotsEmpty:true})
test('only matched actual health loss, resisted attack and truthful expiry qualify',()=>{
  const good=[row('baseline',15,false),row('guard',16,true),row('expired',15,false)]
  assert.deepEqual(compareImpact(good).map(s=>s.damage),[5,4,5])
  for(const altered of [{after:15},{after:20},{after:17},{resistanceAtImpact:false},{before:19},
    {reviewedGroundedLanding:false},{airborneObserved:false},{armorSlotsEmpty:false}])
    assert.throws(()=>compareImpact([good[0],{...good[1],...altered},good[2]]))
  assert.throws(()=>compareImpact([good[0],good[1],{...good[2],after:16}]))
})
test('exact Warrior impact case is mutually exclusive with previous Front Guard and Triad modes',()=>{
  const mode='--warrior-native-impact-only'
  const args=['root','result']
  assert.equal(parseScenario([...args,mode]).warriorImpactOnly,true)
  for(const other of ['--front-guard-talents-only','--talent-triad-only']) {
    assert.equal(parseScenario([...args,other]).warriorImpactOnly,false)
    assert.throws(()=>parseScenario([...args,other,mode]))
  }
})
